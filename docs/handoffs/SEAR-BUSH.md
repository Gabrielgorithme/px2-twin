# SEAR-BUSH: the sear roller becomes a stock DIN 179 drill bush (sessions 1-5, 2026-12-16)

## Plain summary (for Gabriel)
**The study is done, every gate passes, the design is in your CAD (session 2, saved), the twin has re-read it
(session 3), and your answer (a) on the eccentric bush is applied (session 4).** The backup is
`_backups\PX2_backup_2026-12-16_SEAR-BUSH_run2_round2.zip` (checked; session 3's `..._round4.zip` holds the saved files
too, and `..._round5.zip`, checked, is the one from before the bush notch). Each file and dimension is listed in
`docs/cad/SEAR-BUSH.md`.
- **Re-read (session 3):** SolidWorks had been restarted, so the 13 rebuild-only documents were dropped unsaved. PX2
  rebuilds with nothing in What's Wrong, the CAD matches the latch twin's spec (axle 0.0001 mm off), and the latch rows
  and the Monte Carlo on that as-built geometry pass with the same margins (§3, §4).
- **Your answer (a), session 4:** the eccentric bush's notch under the safety's detent wire is now a 40° fan: the old
  1.0 × 0.8 notch swept over 0 to 40° of bush turn. Same 7075 part, same set-up, only that part saved. In the CAD the
  wire now clears the bush from −4° to +45° of turn (before: −4° to +6°), and it still bears on the bolt at every
  setting (§10).

**Found while applying it:**
- The trigger halves' roller pocket had to be regenerated: the Ø7 bush hit the pocket cut for the Ø6 tire.
- The detent wire sits on the eccentric bush's rim once the bush is turned for the new rest (fixed in session 4 by
  your answer (a), §10).
- In the CAD the rest needs the bushes 22.8° down, not 30°.
- Merged with main 12-16 (session 5): PINS-SIMPLE makes the eccentric bushes' offset 0.20 ± 0.03, so the bench sheet's
  turn angles are now read from a table by the offset you measure, and **the bushes never go past 45° of turn** (the
  end of the new notch; on a 0.17 bush that stops the rest at −0.95° instead of −1.0°). The bush is now line P36 and
  the washers K21 (P35 and K20 are PINS-SIMPLE's). Nothing in the CAD changed (Decision 28).

**What you buy and do:**
- **Roller:** a stock DIN 179 A 4 x 7 x 8 drill bush (case-hardened, ground OD 7, bore 4), from norelem.fr. You make
  **one garage cut**: cut it to 6.0 ± 0.1 with a cut-off wheel, square the face on a diamond plate, break the edges.
  The OD and the bore are not touched.
- **Needles:** nine stock Ø1 x 5.8 needles (NRA-1X5.80), **as bought**. The grinding of nine needles to 4.8 (S9) is
  gone.
- **Axle:** Ø2 x 10.3, a rough cut from your Ø2 x 25 dowel stock (P11). Two M2 washers from your kits.

**What changes on the trigger:**
- **The sear's two cheeks become the roller's fork, 7.0 apart.** The centre plate's narrow fork (5.2 slot, 0.9 walls)
  goes. The axle hole stays where it is today (0.02 mm off), now in the cheeks.
- **Because the bush is 1 mm bigger at the same axle, the sear latches 2.8° further closed.** Two settings follow:
  - the sear's close stop moves 2.8° with it: the lobe trim from STOPS-CAD is swept 2.8° further;
  - the trigger's rest goes from −0.33° to −0.80°. TRIG-HW's formula puts the safety-stop bushes 30° down instead of
    12°. In the CAD, the trigger touches the stop bolt at −0.80° with the bushes 22.8° down.
- **The trigger halves' roller pocket is re-cut for the Ø7 bush.** The old one was cut for the Ø6 tire, and the bush
  hit it (7.5 mm³ a side). The new pocket follows the twin's swept outline within 0.01 mm. The trigger's outside
  outline does not change.
- **The sear spring, its jig and its kitchen-scale check are unchanged.**

**Old vs new, the gates** (simulated = latch twin; hand = hand calculation; limits in brackets):

| Gate | Today: Ø6 tire, rest −0.33° | New, as built (CAD re-read, session 3): Ø7 bush, rest −0.80° |
|---|---|---|
| Creep at 517 N μ 0.30, nominal (2-4°) | 3.66° | **3.38°** (simulated) |
| Creep, worst build (full Monte Carlo + nut face; ≤ 3.85 = 0.15° margin) | 4.14° (margin −0.14°) | **3.795°** (margin **0.205°**) (simulated, with the as-built R2.0 lug's compliance; session 1 3.789°) |
| Pull floor at 517 N μ 0.05, nominal (≥ 15 N) | 16.85 N | **17.24 N** (simulated) |
| Pull floor, worst build (≥ 15 N) | 15.07 N | **15.21 N** (simulated) |
| Pull cap at 600 N μ 0.30 (≤ 45 N) | 32.11 N | 32.18 N; worst 34.8 (simulated) |
| Hold R6 (≤ −2°, more preferred) | −5.32° | −4.64°; worst −4.07° (simulated) |
| Self-opening while held at the real 331 N μ 0.30 (< 0) | −0.39° | **−0.53°**; worst −0.39° (simulated; sampled up to half the break, ±0.2°, §9) |
| Creep at the real 331 N μ 0.30 (feel; TRIG-HOLD judges R7 at 517/600 N) | 4.33° | **3.92°** (simulated) |
| Engagement R3 (0.8-1.0 mm) | 0.935 | 0.890; MC 0.844-0.938 (simulated) |
| R1 (≥ 1.0 mm) | 1.361 | 1.584; MC min 1.520 (simulated) |
| Capture, release, R4, R12 push, interference (2D) | pass | pass, every row (simulated) |
| Nut–sear contact R9a at 600 N, 1.3 mrad (≤ 3000 MPa) | 2883 MPa | 2904 MPa (simulated) |
| Roller on the 7075 block, 600 N: aligned / 1.3 mrad (shakedown 1162) | 901 / 1180 MPa | **833 / 1146 MPa** (hand) |
| Needle static safety s0 at 600 N (≥ today) | 3.23 | **3.33** (hand) |
| Roller axle bending at 600 N (pin_static 1200 MPa) | 455 MPa (u 0.38) | 824 MPa (u 0.69) (hand) |
| Axle at the real 408 N (pin_fatigue 700 MPa) | 309 MPa | 561 MPa (u 0.80) (hand) |
| Sear cheek tails that now carry the roller (Sy 655) | (centre plate) | 170 MPa (u 0.26) with session 1's R2.5 lug; **187 MPa (u 0.29)** with the R2.0 lug as built (hand) |
| Trigger neck at 600 N μ 0.30 (FE-TRIG's peak, Sy 503) | 200–213 MPa (u 0.40–0.42, FE) | 225–240 MPa (u 0.45–0.48): FE-TRIG scaled by the block load 427.7 N, section unchanged (hand) |
| 3D interference, sear −34…+4.8° and trigger sweep (CAD) | — | roller vs trigger halves 7.48 mm³ each with the old pocket, **none** after the re-cut; close stop at +4.70…4.75° (design 4.77); detent wire on the turned bush 0.36 mm³ with the old notch; **none from −4° to +45° of bush turn** with the 40° notch (session 4, §10) |

**What the new design costs:** 0.7° less hold (still more than twice the 2° rule), a stiffer-loaded but passing Ø2
axle, one garage cut, and a deeper lobe trim. **What it gains:** every hardened part is bought, no needle grinding, a
real creep margin at the worst build, a better self-opening margin at the real load, and less pressure on the block.

## 1. Parts: the as-bought layout against the one-cut layout
Stock lengths found: DIN 179 bore 4 / OD 7 comes in 8, 12 and 16 only (norelem, Ganter, Kipp); Ø1 needles in 5.8 and 7.8
(123roulement: NRA-1X5.80, NRA-1X7.80-G2). No DIN 179 4 x 7 x 8 on Amazon.fr or AliExpress (searched 12-16).
Today's 5.2 slot fits neither: an uncut bush is 8.0, and a stock needle must be ≤ 5.0 in a 5.0 roller (only 4.8, not
sold to private buyers). So the fork changes, not the parts.

| | L1: as bought | **L2: one cut (chosen)** |
|---|---|---|
| Bush | DIN 179 A 4 x 7 x 8, uncut | the same, cut to 6.0 ± 0.1 (cut-off wheel, diamond plate) |
| Needles | 9 x Ø1 x 7.8 as bought | 9 x Ø1 x 5.8 as bought |
| Axle | Ø2 x 10.2 ± 0.2 from P11 | Ø2 x 10.3 ± 0.1 from P11 |
| Fork | cheeks pocketed 0.70 deep round the axle (1.05 left), gap 8.4 | cheeks as they are, gap 7.0, M2 washer each side |
| Other parts touched | **both trigger halves**: the 8.0 bush overhangs the 7.0 block by up to 0.85 a side, 0.15 from the trigger cheeks: they need a relief | none |
| Contact on the block | **ends on the block's face edges** (the bush is wider than the block): an edge load on 7075 that TRIG-NOBLOCK's model does not cover; 746 / 1139 MPa in that model | ends on the bush's broken edges, as today: 833 / 1146 MPa |
| Your steps on hardened parts | none | one cut of one part (DESIGN_LOCK garage list) |
| Cost | 1 bush (norelem.fr, price not read) + 12 needles Ø1 x 7.8 | 2 bushes (1 spare for the cut, price not read) + 12 needles Ø1 x 5.8 (13.08 €, P23) + 2 washers from your kits |
| Needle s0 / axle u at 600 N | 4.57 / 0.65 | 3.33 / 0.69 |
| Latch gates | same 2D geometry as L2, compliance +0.012° on the break | as the table above |

Hand numbers: `docs/sear_bush/hand_checks.json` (both layouts at the chosen design's loads). Decision 1 says why L2.

## 2. Every dimension that changes
Frame B, sear at its latch pose (as `data/cad_snapshots/2026-12-15_STOPS-CAD.json`).

| Part | Today (STOPS-CAD) | New |
|---|---|---|
| Roller | Ø6 x 5.0 tire, R0.3 edges, on 9 x Ø1 x 4.8 needles | DIN 179 bush Ø7 (bore 4) x 6.0 ± 0.1, edges broken 0.3, on 9 x Ø1 x 5.8 |
| Roller axle | Ø2 x 7 in the centre plate's fork walls, B(−201.8642, 0.6512) | Ø2 x 10.3 through both cheeks, **B(−201.8449, 0.6459)**: 0.020 mm toward the block along the force line (−0.9638, 0.2668) |
| Centre plate (7.0) | fork: 5.2 slot, 0.9 walls, Ø2 hole | fork removed: tail cut at R3.8 round the axle (0.3 to the bush) |
| Cheeks (2 x 1.75) | stop short of the roller | session 1: tail lug R2.5 round the axle, hulled to the R3.05 pivot boss. **As built (session 2):** the old centre-plate tail outline (R1.05 corner, R2.0 lug round the axle, R0.1, R9.4, R0.1), so the 2D outline is unchanged; Ø2 H7 hole at (8.9442, −6.4122) from the pivot in the sear sketch, reamed through both cheeks together |
| Trigger halves (CAD-D3, both) | roller pocket cut for the Ø6 tire | **pocket regenerated** for the Ø7 bush (TRIG-FIX generator `st_roller_clear`, + 0.3): four arcs R3.822, R3.813, R10.771 and R3.793 plus two R1.1 tool corners; 30.6 mm³ less steel per half (TriggerLeft 3475.5 → 3444.9 mm³) |
| Washers | none | 2 x M2 (ISO 7089, 2.2 x 5 x 0.3) between the bush and the cheeks: bush end play 0.15-0.65, needle end play 0.45-0.93 (today 0.4) |
| Lobe trim (close stop) | sleeve swept to 0.0°: meets the sleeve at +1.915°, 3.326 mm², 1.328 deep | swept to +2.8°: meets it at **+4.768°**, 3.752 mm², 1.429 deep, 0.50 from the head (`stop_trim.json`) |
| Trigger rest | −0.33° (bushes 12° down) | **−0.80°**: TRIG-HW's formula gives 30.3° down (it allows 39°). In the CAD, first contact with the stop bolt is at −0.805° with the bushes **22.8°** down (Decision 13) |
| Sear spring | 0.71-0.80 kg at 198.6° (closing 38.2-43.1 N·mm at the latch) | unchanged; closing at the new latch 24.2-29.1 N·mm |
| Latched poses (517 N, twin) | sear −0.05° / nut +0.32° (B2's rows give the same) | sear +2.8° / nut −1.34° |

**Unchanged:** the frozen steel nut and the release block, outlines and faces. Only the place where they touch moves
(R3 0.935 → 0.889). Also unchanged: the trigger's outer outline, the frame plates, pins C and D, the STOPS-CAD nut
stop and the sear spring. Session 1 also listed the whole trigger outline as unchanged, which was wrong: the roller
pocket changes (row above, Decision 9).

## 3. Latch rows, row by row (simulated)
`docs/sear_bush/bush_twin.py` → `bush_twin.json` (raw rows in `audit_out/`, git-ignored). Spec: TRIG-NUT's steel nut,
the TRIG-FIX generator's sear and trigger with the roller OD and axle moved, the 4140 sear's own FE deflection
(SEAR-7075, scaled with the load) as a fixed offset at the nose and axle, the cheek fork's extra axle compliance
(21.5 µm at 517 N, hand), and STOPS-CAD's tooth ring. Loads and springs: TRIG-HOLD's seven cases and STOPS-CAD's six
stop and spring cases, with the sear close stop at 2.03 + 2.8 and the sear spring at the latch 14 N·mm lower.
Cells: hold / held / break / pull lower-upper / R1 / R3 / R4.

| case | today Ø6, rest −0.33 | new: bush, axle −0.52 from B2, rest −0.80 | fails today / new |
|---|---|---|---|
| d517_mu005 | -5.32 / -1.90 / 3.21 / 16.85-23.81 / 1.361 / 0.935 / 0.657 | -4.63 / -1.48 / 3.02 / 17.22-24.41 / 1.585 / 0.889 / 0.642 | — / — |
| d517_mu030 | -5.32 / -1.34 / 3.66 / 20.10-28.43 / 1.361 / 0.935 / 0.618 | -4.63 / -1.12 / 3.37 / 20.03-28.42 / 1.585 / 0.889 / 0.615 | — / — |
| d600_mu005 | -5.32 / -1.80 / 3.10 / 18.95-26.81 / 1.358 / 0.934 / 0.668 | -4.65 / -1.60 / 2.93 / 19.38-27.52 / 1.582 / 0.891 / 0.651 | — / — |
| d600_mu030 | -5.32 / -1.63 / 3.50 / 22.68-32.11 / 1.358 / 0.934 / 0.633 | -4.65 / -1.27 / 3.24 / 22.62-32.13 / 1.582 / 0.891 / 0.626 | — / — |
| r331_mu005 | -5.29 / -1.12 / 3.69 / 12.15-17.09 / 1.367 / 0.937 / 0.614 | -4.59 / -1.01 / 3.44 / 12.38-17.47 / 1.591 / 0.887 / 0.606 | — / — |
| r331_mu030 | -5.29 / -0.39 / 4.33 / 14.32-20.17 / 1.367 / 0.937 / 0.557 | -4.59 / -0.70 / 3.92 / 14.27-20.15 / 1.591 / 0.887 / 0.568 | R7 / — |
| r408_mu030 | -5.30 / -1.05 / 3.97 / 16.72-23.59 / 1.365 / 0.936 / 0.589 | -4.61 / -0.97 / 3.63 / 16.65-23.56 / 1.589 / 0.888 / 0.592 | — / — |
| stops: 600 μ0.30, nut 42.85, ss 43.4 | -5.32 / -1.35 / 3.61 / 23.08-32.66 / 1.358 / 0.934 / 0.623 | -4.65 / -1.18 / 3.33 / 23.02-32.68 / 1.582 / 0.891 / 0.619 | — / — |
| stops: 517 μ0.05, nut 42.85, ss 43.4 | -5.32 / -1.62 / 3.31 / 17.33-24.46 / 1.361 / 0.935 / 0.648 | -4.63 / -1.50 / 3.12 / 17.69-25.05 / 1.585 / 0.889 / 0.635 | — / — |
| stops: 600 μ0.30, nut 42.0, sear stop low | -5.32 / -1.35 / 3.61 / 23.08-32.66 / 1.358 / 0.934 / 0.623 | -4.65 / -1.18 / 3.33 / 23.02-32.68 / 1.582 / 0.891 / 0.619 | — / — |
| stops: 517 μ0.05, nut 43.7, sear stop high | -5.32 / -1.62 / 3.31 / 17.33-24.46 / 1.361 / 0.935 / 0.648 | -4.63 / -1.50 / 3.12 / 17.69-25.05 / 1.585 / 0.889 / 0.635 | — / — |
| stops: 600 μ0.30, ss 56.0 | -5.32 / -1.35 / 3.62 / 23.02-32.57 / 1.358 / 0.934 / 0.622 | -4.65 / -1.17 / 3.34 / 22.97-32.61 / 1.582 / 0.891 / 0.618 | — / — |
| stops: 517 μ0.05, ss 56.0 | -5.32 / -1.55 / 3.31 / 17.26-24.37 / 1.361 / 0.935 / 0.648 | -4.63 / -1.50 / 3.12 / 17.64-24.98 / 1.585 / 0.889 / 0.635 | — / — |

- Capture, release, R4, R12 push (32.9°) and the 2D interference (0.0) pass on every row, old and new.
- The today column reproduces SEAR-7075B's 4140 rows (3.66°, 16.85 N, −5.32°, held −0.39°).
- "R7" at 331 N is information: TRIG-HOLD decision 1 judges creep and the floor at 517/600 N. The new design brings
  the real-load creep under 4° anyway (4.33 → 3.92°).
- The twin's own R9a "st" numbers use TRIG-FIX's OD 6 radius; the 7075 block is judged with TRIG-NOBLOCK's model (§5).
- R8's chk1 flag is its old 15-30 N acceptance reading for split-μ rows (today's 600 N rows trip it too). The window
  here is DESIGN_LOCK's 15-45 N.

## 4. Tolerance Monte Carlo (simulated)
**Method.** The d12 sample (hold_twin's seed 1214) moves the sear and trigger faces, edge break, the nose and axle
seats, the sear and trigger outline offsets and the three pivots, regenerated through TRIG-FIX's generator on the
TRIG-NUT spec. This is more than TRIG-HOLD's pivot-only run, and it is also run on today's tire for the comparison. The
nut is the frozen steel outline, so its face term is added from TRIG-FIX's d12 corner (ns face −0.08: break +0.107° at
517 N μ 0.30, floor −0.63 N at 517 N μ 0.05), linearly on the worst draw (conservative), with the RSS basis beside
it. Gate: break ≤ 3.85° at 517/600 N μ 0.30 (4.0 minus 0.15), floor ≥ 15 N at 517 N μ 0.05. Summary:
`docs/sear_bush/mc_summary.json` (`bush_twin.py mcsum`).

| Design | n | break range 517 / 600 N μ 0.30 | creep worst: linear / RSS | floor min (517 μ 0.05) | floor worst: linear / RSS | gate |
|---|---|---|---|---|---|---|
| today: Ø6, rest −0.33 | 12 | 3.41-4.04 / not sampled | 4.144 / 4.052 | 15.70 | 15.07 / 15.54 | fails creep |
| candidate 1: axle −0.37, rest −0.50, stop +2.0 | 12 | 3.08-3.73 / 2.95-3.58 | 3.838 / 3.749 | 14.92 | **14.29 / 14.71** | fails the floor |
| **chosen: axle −0.52, rest −0.80, stop +2.8** | 12 | 3.10-3.68 / 2.98-3.55 | **3.789 / 3.700** | 15.82 | **15.19 / 15.68** | passes |

- **The chosen design passes:** worst creep 3.79° (margin 0.21° over the 0.15° asked), worst floor 15.19 N.
- **Across its draws:** R3 0.844-0.939 (0.8-1.0), R1 ≥ 1.520, hold ≤ −4.06°, held at 331 N μ 0.30 ≤ −0.30°, pull
  ≤ 34.8 N (45). No rule fails on any draw at the design loads.
- **The band's low end (2°):** the lowest break is at 600 N μ 0.05 (not sampled): 2.93° nominal. With the 517 N
  μ 0.05 draws' spread (−0.26°) and the nut face (−0.11°) it stays above 2.56°, 0.56° over 2°.
- **Compliance:** the cheek fork's compliance in L2 is 1.7 µm more than the twin used, which adds +0.004° to the
  break: 3.79° stays inside the margin.
- **Today's tire fails the same gate:** its own draws break up to 4.04° at 517 N μ 0.30 before the nut face is
  added.
- **At the real 331 N μ 0.30** (information, see §3), the chosen design's draws break at 3.64-4.25°. Today's tire
  was sampled at 517 N only; its nominal at 331 N is 4.33°.

**How the point was found** (from `bush_twin.json`, rows at 4140 compliance):
- B2's place (axle 0.5 mm further from the block than today's, contact kept) gives 3.97° nominal and 4.05° with sear
  flex: no margin left.
- Moving the axle along the block face (u) acts exactly like the rest stop. Moving it along the force line toward the
  block (v) lowers the creep by about 0.21° per 0.1 mm and the floor by 0.55 N, and latches the sear 0.56° further
  closed. A heavier rest raises the creep by about 1.0° and the floor by 5.5 N per degree.
- So rest alone trades creep for floor. v and rest moved together keep the floor and lower the creep, until the sear
  close stop and R3 run out.
- Candidate 1 (v −0.37, rest −0.50) had the creep margin (3.84°) but the floor fell to 14.3 N at the worst build. The
  chosen point (v −0.52, rest −0.80) was solved from those slopes; its rows came out better than the linear estimate.

## 5. Contact, needles and sections (hand)
`docs/sear_bush/hand_checks.py` → `hand_checks.json`, N_st from the chosen design's rows (600 N μ 0.30: 427.7 N,
today 375.9; the bigger bush at the same axle takes more of the nut's push). Today's figures are recomputed in the
same models at the twin's 375.9 N, so they sit about 1 % under TRIG-NOBLOCK's, which used TRIG-FIX's 380.3 N
(906 MPa, s0 3.19).
- **Block (TRIG-NOBLOCK's model: 7075-T6 shakedown 1162, first yield 840 MPa).** L2: contact 5.3 mm (5.9 − 2 x 0.3),
  R_eff 2.21 (Ø7 on the R6 face). 600 N: 833 aligned, 1146 at 1.3 mrad, 1276 at 2.0 mrad; today 901 / 1180 / 1305.
  Under shakedown at the TRIG-FIX tilt, below today in every case. The 2.0 mrad case is over shakedown for both, as in
  TRIG-NOBLOCK. The two-cheek axle spans 8.75 instead of 6.1, so a 0.02 mm hole offset tilts it 2.3 mrad: the holes
  are reamed through both cheeks together (Next steps).
- **Needles (ISO 76, full complement, 9 x Ø1 on Ø3 pitch).** Overlap 6.0 + 5.8 − 6.4 = 5.4 mm, the same convention as
  today's 5.0 + 4.8 − 5.2 = 4.6. C0 1426 N, s0 3.33 at 600 N (today 3.23). At the worst stack of the length tolerances
  (overlap 4.97) s0 is 3.07. Today's 3.23 is nominal too, and its own tolerance stack lowers it the same way.
  Heaviest needle on the axle: 2110 MPa (today 2143).
- **Axle (simply supported on the cheek mid-planes, load spread over 5.4).** 824 MPa at 600 N (pin_static 1200:
  u 0.69), 561 MPa at the real 408 N (pin_fatigue 700: u 0.80), deflection 30 µm. Today 455 MPa. It passes the
  project's pin allowables (`docs/fe/trig/loads.py`) with less margin than today. The review's "about 695 MPa" was low:
  it used today's 380 N.
- **Cheek tails.** Each carries N_st / 2 = 214 N at 600 N: 170 MPa at the boss edge (Sy 655: u 0.26). Lug shear-out
  41 MPa, hole bearing 68 MPa.
- **Compliance fed to the twin.** Axle bending (8.75 span against today's 6.1) plus the two cheek tails: 23.1 µm
  along the force line at 517 N. The twin used 21.5 µm (+0.004° on the break, see §4).
- **The R2.0 lug as built** (session 2, `cheek_lug_r20.py` → `cheek_lug_r20.json`, the same model with LUG_R 2.0):
  - Boss edge 186.7 MPa at 600 N (u 0.285). Pocket edge 125.8 MPa. Lug shear-out 61.1 MPa. Hole bearing 67.9 MPa.
  - Compliance 24.7 µm at 517 N, 3.3 µm more than the twin used: +0.007° on the break.
  - Worst-build creep 3.79 → 3.80°, margin 0.20° (rule ≥ 0.15).

- **Trigger neck under the higher N_st** (session 3, hand-scaled FE). FE-TRIG's governing trigger peak is the neck
  bend, 200.0 MPa at N_st 380.3 N (600 N μ 0.30; 213.1 with the seat refinement) and 173.0 MPa at 327.5 N: linear,
  0.526 MPa/N. The regenerated roller pocket does not reach it: the shortest section through the peak point
  B(−200.09, −3.10) is 2.943 mm in both the old and the new trigger outline, and the material the pocket removed is
  1.07 mm away (outlines of the TRIG-NUT spec and `searbush_asbuilt_spec.json`). Scaled to the new N_st 427.7 N:
  **225–240 MPa (u 0.45–0.48 against Sy 503)**; at the real 408 N (N_st 291.1 N): 153–163 MPa against the 7075 fatigue
  allowable 303.4 MPa (`docs/fe/trig/loads.py`, u 0.50–0.54). Both pass; no FE re-run is needed for this task.

## 6. The close stop and the spring
`docs/sear_bush/stop_trim.py` → `stop_trim.json`, using TRIG-STOPS' own functions (session 4 `trim`).
- **Trim:** the sleeve (grown 0.2) is swept to +2.8° instead of 0.0°. The trimmed lobe meets the true sleeve at
  +4.768° (twin: 2.03 + 2.8 = 4.83). Latched at +2.8°, the sear keeps 1.97° to its close stop (design S: 1.9°).
  Area 3.326 → 3.752 mm², depth 1.328 → 1.429; 0.50 mm left to the head (design S 0.79).
- **Bare Ø3 dowel in the rib's plane** (TRIG-STOPS' dowel position): 0.461 mm to the new close stop and 0.428 mm at the
  top of the stop band (+6.0°), against design S's 0.549 (rule ≥ 0.2). STOPS-CAD moved the dowel 0.4 mm (eccentric
  sleeve) and found the sear reaching it only past −48.6° opening; the CAD step re-checks the closing side.
- **Spring:** the same stock spring, the same jig (Ø3 rod, 198.6°) and the same 0.71-0.80 kg reading.
  - The cocking balance (≥ 1.5 from −31 to −19°) and the wire stress (0.525 Rm) are absolute geometry: unchanged.
  - At the new latch, the leg is 2.2° less wound, so the closing torque is 14 N·mm lower: 24.2-29.1 N·mm.
  - No rule sets it at the latch: TRIG-HW's design value was 28.1 at its latch and 18.8 at its close stop.
  - The twin ran the latch rows with 14 N·mm less. The s4 pair shows 12.6 N·mm moves the break 0.005° and the floor
    0.05 N.

## 7. Fit: lever, safety, interference
- 2D (simulated): no sear–trigger–nut interference on any row; capture and release pass with the stops at their band
  ends.
- The sear's 2D outline is unchanged except at the lobe trim, which only removes material. Its swing now ends at +4.77°
  instead of +1.9° when unloaded.
- The trigger's rest at −0.80° is inside the −1.58…+22.3° sweep TRIG-HW checked against the lever dowel (1.02 mm),
  the Tensioner, pins C and D. The safety's free travel (0.80°) is the same at every bush setting (TRIG-HW).
- **3D (CAD, session 2)**: IInterferenceDetectionMgr on the 51 trigger-area components, poses set by rotating the sear
  and trigger groups about their pivots. Every pose number is in `docs/cad/SEAR-BUSH.md`.
  - Cocked: the bush hit both trigger halves (7.48 mm³ each, old pocket). Regenerated pocket: none. Bush and washers
    between the cheeks: clear.
  - Close stop: first contact between +4.70° and +4.75° (design +4.768°). Opening stop: between −33.9° and −34.0°
    (spec −33.9 ± 0.5). Fired (sear −34°, trigger +20.51°): no sear–trigger contact.
  - Trigger rest: first contact with the stop bolt at −0.805° (bushes 22.8°). Overtravel stop at about +19.86°:
    inside TRIG-HW's absolute 18.92–22.09° band and above its ≥ 18° rule (re-cock 17.52°), and above the pocket's 16°
    sweep (session 3 check of the session 2 number).
  - The detent wire on the turned bush's rim, 0.31 + 0.04 mm³ at 22.8°: fixed in session 4 by the 40° notch (§10).
  - Only pre-existing or designed overlaps remain: screw threads, the TPU sleeve, the spring leg's preload and the
    nose dowel.

## 8. The review's other ideas (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md, model output, checked)
- **Cheeks as the fork (§5):** taken (L2). Its numbers checked: block "about 780 MPa" against 801 MPa at the same
  load (candidate 1) and 833 at the chosen design's; axle "695 MPa" against 732 MPa at 380 N and 824 at 427.7 N.
- **Pin C moved so the spring needs no re-bend (idea 7):** not taken. Design S already accepts the spring on a kitchen
  scale (TRIG-STOPS session 6), which catches the ±3° bend error the review worried about. Moving pin C would move a
  hole in the six frame plates STOPS-CAD just edited.
- **Ø2 spring pins for C and D (§4):** not part of the roller and not changed. Pin D is Ø3 since design S, and pin C
  is cut from P11 stock.
- **Plain roller (idea 8):** stays the documented fallback only (it fails creep above a journal friction of 0.07).

## 9. Twin re-read and the latch rows on it (session 3)
- **Re-read** (`python -m tools.cad_sync cosmetic --tag searbush --no-mesh`, details in `docs/cad/SEAR-BUSH.md`): PX2
  rebuilt in Load with What's Wrong empty, 120 parts read, assembly STEP `PX2_2026-12-16.STEP`, the 175 CAD files
  unchanged. Record `audit_out/sear_bush/2026-12-16_searbush.json`. The guard refuses, as it must for a changed sear:
  against STOPS-CAD's read it lists exactly this task's parts and poses, plus other tasks' material and pin changes.
- **The CAD is the spec** (`docs/sear_bush/reread_check.py` → `reread_check.json`, 19 of 19 match): the axle bore at
  the reference pose is 0.0001 mm from the spec's B(−201.8449, 0.6459), the sear sits at 2.7908°, the roller is Ø7 /
  bore 4 × 6.0, the axle Ø2 × 10.3, nine needles × 5.8, two washers, every volume as logged, the three pivots on the
  spec's.
- **The sims' inputs** are therefore `docs/sear_bush/searbush_asbuilt_spec.json` (rigid outlines, rest −0.80°, close
  stop 4.83°, spring −14 N·mm at the latch) plus the per-load offsets of `bush_twin.spec_path`. The one input that
  changes is the cheek fork's compliance: design key `l2cad_v-0.52_c2.8_s-14.0` uses the R2.0 lug as built
  (`L2_EXTRA_517_CAD`, 24.7 µm at 517 N, `cheek_lug_r20.json`) instead of session 1's 21.5 µm. Session 1's `l2_*` rows
  keep their input and still reproduce.
- **Rows on the as-built geometry** (simulated; hold / held / break / pull / R1 / R3 / R4, as §3):

| case | session 1 (`l2_*`, 21.5 µm) | as built (`l2cad_*`, 24.7 µm) | fails |
|---|---|---|---|
| d517_mu005 | -4.63 / -1.48 / 3.02 / 17.22-24.41 / 1.585 / 0.889 / 0.642 | -4.64 / -1.51 / 3.03 / 17.24-24.44 / 1.584 / 0.890 / 0.643 | — |
| d517_mu030 | -4.63 / -1.12 / 3.37 / 20.03-28.42 / 1.585 / 0.889 / 0.615 | -4.64 / -1.26 / 3.38 / 20.06-28.45 / 1.584 / 0.890 / 0.615 | — |
| d600_mu005 | -4.65 / -1.60 / 2.93 / 19.38-27.52 / 1.582 / 0.891 / 0.651 | -4.66 / -1.79 / 2.93 / 19.41-27.55 / 1.580 / 0.892 / 0.652 | — |
| d600_mu030 | -4.65 / -1.27 / 3.24 / 22.62-32.13 / 1.582 / 0.891 / 0.626 | -4.66 / -1.53 / 3.25 / 22.65-32.18 / 1.580 / 0.892 / 0.626 | — |
| r331_mu005 | -4.59 / -1.01 / 3.44 / 12.38-17.47 / 1.591 / 0.887 / 0.606 | -4.60 / -1.22 / 3.44 / 12.39-17.48 / 1.590 / 0.887 / 0.606 | — |
| r331_mu030 | -4.59 / -0.70 / 3.92 / 14.27-20.15 / 1.591 / 0.887 / 0.568 | -4.60 / -0.53 / 3.92 / 14.28-20.16 / 1.590 / 0.887 / 0.568 | — |
| r408_mu030 | -4.61 / -0.97 / 3.63 / 16.65-23.56 / 1.589 / 0.888 / 0.592 | -4.62 / -0.98 / 3.63 / 16.67-23.59 / 1.588 / 0.888 / 0.593 | — |
| stops: 600 μ0.30, nut 42.85, ss 43.4 | -4.65 / -1.18 / 3.33 / 23.02-32.68 / 1.582 / 0.891 / 0.619 | -4.66 / -1.18 / 3.34 / 23.05-32.73 / 1.580 / 0.892 / 0.619 | — |
| stops: 517 μ0.05, nut 42.85, ss 43.4 | -4.63 / -1.50 / 3.12 / 17.69-25.05 / 1.585 / 0.889 / 0.635 | -4.64 / -1.39 / 3.12 / 17.71-25.08 / 1.584 / 0.890 / 0.635 | — |
| stops: 600 μ0.30, nut 42.0, sear stop low | -4.65 / -1.18 / 3.33 / 23.02-32.68 / 1.582 / 0.891 / 0.619 | -4.66 / -1.18 / 3.34 / 23.05-32.73 / 1.580 / 0.892 / 0.619 | — |
| stops: 517 μ0.05, nut 43.7, sear stop high | -4.63 / -1.50 / 3.12 / 17.69-25.05 / 1.585 / 0.889 / 0.635 | -4.64 / -1.39 / 3.12 / 17.71-25.08 / 1.584 / 0.890 / 0.635 | — |
| stops: 600 μ0.30, ss 56.0 | -4.65 / -1.17 / 3.34 / 22.97-32.61 / 1.582 / 0.891 / 0.618 | -4.66 / -1.18 / 3.35 / 23.00-32.65 / 1.580 / 0.892 / 0.619 | — |
| stops: 517 μ0.05, ss 56.0 | -4.63 / -1.50 / 3.12 / 17.64-24.98 / 1.585 / 0.889 / 0.635 | -4.64 / -1.51 / 3.12 / 17.66-25.01 / 1.584 / 0.890 / 0.635 | — |

- **Every rule passes on every row.** Against session 1 the break moves +0.005 to +0.010° and the pull +0.02 to
  +0.05 N (the 3.2 µm of extra compliance), R1 −0.001, R3 +0.001. Capture, release, R12 push 32.9° and the 2D
  interference (0.0) are unchanged.
- **The held value moves by up to 0.26° either way.** It is the least self-closing trigger position sampled up to half
  the break. A break 0.004° longer adds or drops a sample right at that boundary: at 331 N μ 0.30 the as-built run
  takes 17 positions instead of 16, and the 17th, at about 1.96°, reads −0.53° (session 1: −0.70° over 16). The
  physics did not change. −0.53° is the value to use, and it still passes (< 0).
- **Monte Carlo on the as-built geometry** (the same 12 full d12 draws, nut face added as §4):

| Design | n | break range 517 / 600 N μ 0.30 | creep worst: linear / RSS | floor min (517 μ 0.05) | floor worst: linear / RSS | gate |
|---|---|---|---|---|---|---|
| today: Ø6, rest −0.33 | 12 | 3.41-4.04 / not sampled | 4.144 / 4.052 | 15.70 | 15.07 / 15.54 | fails |
| session 1: axle −0.52, rest −0.80, stop +2.8 (21.5 µm) | 12 | 3.10-3.68 / 2.98-3.55 | 3.789 / 3.700 | 15.82 | 15.19 / 15.68 | passes |
| **as built: the same with the R2.0 lug (24.7 µm), re-read CAD** | 12 | 3.11-3.69 / 2.98-3.56 | 3.795 / 3.706 | 15.84 | 15.21 / 15.70 | passes |

- **Across the as-built draws:** R3 0.844–0.938 (0.8–1.0), R1 ≥ 1.520, hold ≤ −4.07°, held at 331 N μ 0.30 ≤ −0.39°,
  pull ≤ 34.8 N (45). At the real 331 N μ 0.30 the draws break at 3.65–4.25° (information, as in §3). No rule fails
  on any draw at the design loads. The margin is 0.205°, as session 2's hand estimate for the R2.0 lug said (0.20°).
- **Rest −1.0° (TRIG-HW's cap, for the bench sheet):** nominal parts, 517 N: hold −5.06°, break 3.23° (μ 0.05) / 3.58° (μ 0.30), pull 18.5-30.5 N, R3 0.923, R1 1.583, no rule fails. Adding the as-built Monte Carlo's worst creep spread and the nut face (+0.42°) gives about 4.00° at the worst build.

## 10. The eccentric bush's notch: Gabriel's answer (a) (session 4)
Gabriel 12-16: "a" to "its notch becomes a curved slot covering 0 to 40 deg, so the safety's detent wire stays clear
wherever the trigger rest is set". Applied to `EccentricBush` (one part for both bushes) after checking
`_backups\PX2_backup_2026-12-16_SEAR-BUSH_run2_round5.zip` (231 entries, testzip OK, holds the bush as it was). Only that
part was saved. Every dimension and number: `docs/cad/SEAR-BUSH.md`, session 4.
- **The new notch is the old 1.0 × 0.8 band swept 40° about the bush axis**: every place the old notch passes while the
  bush turns from 0 to 40° down. Same 0.8 depth from the outer face, same 7075 part, cut from the face in the same
  set-up (seen along the bush axis it has no internal corner: flat_mill_check 0 items). A blunt 140° tooth of rim stays
  between the band's two outer edges. Volume 138.093 → 134.660 mm³ (−0.010 g). The sketch stays fully defined.
- **Only the band the wire meets is swept.** On the +y (wire) side the bush fits one way only (notched face out, index
  mark on the offset side), so that band is always the top one there. The other band is the top one only on the −y
  bush, which has no wire.
- **Old vs new** (CAD geometry; the new notch from the CAD's interference check, the old one from
  `docs/sear_bush/notch_sweep.py`, a numeric model of the same geometry that matches the CAD's volumes to 0.001 mm³):

| Bush turn down | What it is | Wire on bush, old notch (mm³) | Wire on bush, new notch (mm³) | Wire on bolt, either notch (mm³) |
|---|---|---|---|---|
| 0° | rest 0 by TRIG-HW's formula | 0 | 0 | 0.090 |
| 10° | | 0.040 | 0 | 0.064 |
| 12° | TRIG-HOLD's setting (rest −0.33°) | 0.087 | 0 | — |
| 22.8° | **the set point in the CAD** (rest −0.80°) | 0.357 (CAD 0.356) | 0 | 0.038 |
| 30° | the set point by TRIG-HW's formula (30.3°) | 0.446 | 0 | 0.026 |
| 40° | TRIG-HW's cap (39°, rest −1.0°) | 0.507 | 0 | 0.014 |
| **Clear range** | | −4° … +6° (touches at −5° and 6.2°) | **−4° … +45°** (touches at −5° and 46°) | on the bolt at every angle |

- **In rest terms** (TRIG-HW's formula, rest −1.585 sin β): the new clear range −4° … +45° is a rest of +0.11° … −1.12°,
  so Gabriel's rest 0 … −1.0° is covered with room at both ends; the old one (−4° … +6°) stopped at −0.17°. The CAD's
  own rest/turn relation is steeper (measured −0.78 … −0.91° at 21.9 … 26.2°), which puts its −0.80° at 22.8°, well
  inside.
  With PINS-SIMPLE's offset tolerance (0.20 ± 0.03, merged 12-16) the formula needs up to 47.9° for −1.0° on a 0.17
  bush, so the bench sheet also stops the bushes at 45° of turn (Decision 28).

- **The wire on the bolt** is set by the bush turn, not by the notch: the bolt sits in the bush's bore, 0.20 off its
  axis, so its V-groove moves 0.20 sin β away from the wire. The CAD's straight wire sits 0.204 − 0.20 sin β mm into
  the groove (0.20 at 0°, 0.13 at 22.8°, 0.075 at 40°): it still bears on the bolt everywhere. The designed 0.10 mm³ is
  the CAD at −4°; at the set point it is 0.038 mm³. On the real wire, with TRIG-HW's 0.5 mm preload (`assumed` linear),
  the bolt moving away costs 0.078 mm of preload at 22.8° (−16 %), 0.10 at 30° (−20 %) and 0.13 at 40° (−26 %), against
  0.042 (−8 %) at TRIG-HOLD's 12°: the Safe / Fire click gets a little softer, it is not lost. The bench sheet's step 6
  now asks for the click.
- **Load on the bush** (hand): the notch removes 0.8 of the 7.0 length over part of the rim. At TRIG-HW's 150 N yank
  (667 N on the bolt, `assumed` shared equally by the two bushes) the bolt's bearing in the bore goes from 11.9 to
  13.4 MPa if the notch sat right under the load (23.8 to 26.9 MPa if one bush took it all), against TRIG-HW's 250 MPa
  for 7075: negligible. FE-KNOB's bush field (45 N overtravel, 6.1 MPa outside the masked notch corners) was solved on
  the old notch and is left as it is (Decision 26).
- **Not changed:** the bush's OD, bore, offset, length and pose (22.8°), the bolt, the wire, the plates, every latch
  number of §3, §4 and §9 (no simulation reads the notch: `data/cad_sim_deps.json` probes the bush's cylinders and
  position only).
- **Twin re-read** (`python -m tools.cad_sync cosmetic --tag searbush4 --no-mesh`, with every SolidWorks document closed
  and nothing unsaved): PX2 rebuilt in Load with What's Wrong empty, 120 parts read in 8 min, the 175 CAD files the same
  size and time before and after, assembly STEP `PX2_2026-12-16_b.STEP` (sha256 ea6df8a3…). Against session 3's read
  (`docs/sear_bush/reread_diff.py` → `reread_diff.json`) exactly one part changed: EccentricBush, volume 138.093 →
  134.660 mm³, mass 0.3880 → 0.3784 g, centre of mass 0.093 mm. Its bores, box and both poses are unchanged, and so is
  every other part. The guard refuses as in session 3 (Decision 18), with one new line: the bush's mass −2.49 % (over
  its 1 % flag). No simulation reads that mass (the bush is a fixed part; the latch reads its bore's position), so it
  is accepted with the rest of the reference (Next steps 2). The record is kept in `audit_out/sear_bush/`.

## Decisions
1. **Layout L2 (bush cut once to 6.0, cheeks as the fork) over L1 (8.0 bush as bought).**
   - L1's 8.0 bush is wider than the frozen 7.0 release block. Its contact would end on the block's face edges, an edge
     load on 7075 outside TRIG-NOBLOCK's model, and CAD-D3's trigger halves would need a relief beside the block.
   - L2 loads the block like today's roller. Session 1 said it changes no trigger part. That was wrong: the trigger
     halves' roller pocket is re-cut (Decision 9). That pocket follows from the Ø7 OD, so L1 needs it too.
   - Its one cut is on DESIGN_LOCK's garage list (cut-off wheel, diamond plate, ±0.1, one part, no running surface
     touched).
   - The acceptance line's "used as bought" is read through spec §1, which allows that cut when it clearly beats the
     as-bought layout. L1 is fully checked (`hand_checks.json`): Gabriel can reverse this.
2. **Axle at today's hole (0.52 mm from B2's), close stop +2.8°, rest −0.80°.**
   - It is the only stock-bush point found that keeps both the worst-build creep ≤ 3.85° and the floor ≥ 15 N.
   - B2's place fails creep. Candidate 1 (−0.37, −0.50, +2.0) failed the floor (14.3 N). Rest alone trades one for
     the other.
3. **Less hold (−4.63° against −5.32°).** R6's "more hold preferred" gives way to the creep margin the spec asks for.
   The 2° rule keeps a 2.6° margin, and self-opening at the real load improves.
4. **Same sear spring and the same scale acceptance.**
   - Its latch torque drops to 24.2-29.1 N·mm. No rule sets it there; the cocking balance rule is unchanged.
   - Re-bending for more preload was rejected: the wire is already at 0.525 Rm against about 0.53.
5. **Full Monte Carlo on the steel-nut spec, with the frozen nut's face added from TRIG-FIX's corner.** The corner is
   added linearly to the worst draw (conservative). TRIG-HOLD added every face term from corners. Here only the nut
   face is, because the sample regenerates the sear and the trigger.
6. **Pull window read as DESIGN_LOCK's 15-45 N** (floor at 517 N μ 0.05, cap at 600 N μ 0.30). chk1's R8 flag (15-30 N
   for split-μ rows) is shown but not used, as for today's rows.
7. **Needle s0 compared nominal to nominal** (3.33 against today's 3.23, same overlap convention, both at the twin's
   own N_st).
8. **Bush source: norelem.fr** (French site, third in his order): Amazon.fr and AliExpress have none. Ganter at
   ehorst.de is the EU fallback.

9. **The trigger halves' roller pocket is regenerated** (session 2; session 1 had it unchanged).
   - The first interference check found the Ø7 bush in both halves: 7.48 mm³ each, at the cocked pose.
   - The new pocket is four arcs fitted to the TRIG-FIX generator's swept outline for this design (`st_roller_clear`,
     every roller pose over sear −42…2° × trigger 0…16° clear of the block, + 0.3). It stays within 0.0099 mm of that
     outline, and each radius is set so the CAD cut contains the twin's cut. There are two R1.1 tool corners.
   - It disturbs the least: Line13 and the R5 arc stay, and TriggerRight follows (derived).
10. **The cheek lug follows the old centre-plate outline (R2.0), not session 1's R2.5 hull.**
    - The 2D outline the twin uses stays exactly as it was, and the sketch reuses the old geometry.
    - Re-checked: 187 MPa (u 0.29), +0.007° on the break, worst-build margin 0.20° (§5).
11. **Fork slot feature deleted.** It only cut the centre plate's fork, which is gone. ForkSlotSketch is kept
    (DESIGN_LOCK §6: nothing renamed or deleted at file level; the sketch stays fully defined).
12. **CAD poses.**
    - Parallel20 (sear at the old pose) became Angle18 = 2.7908°: the rigid latch with the Ø7 bush.
    - Nut Angle3 = 2.4793°. Trigger Angle4 = 2.3346° (rest −0.80°).
    - The rigid latch is the CAD's nominal pose. The loaded poses (sear +2.8°) are the twin's.
13. **The bush angle is set by touch in the CAD (22.8°), not by TRIG-HW's formula (30.3°).**
    - At 26.22° the trigger first touched the bolt at −0.909°, at 21.9° at −0.778°, and at 22.8° at −0.805°.
    - The CAD's slot, bolt and trigger nose therefore sit about 0.03 mm off the formula's geometry.
    - The eccentric bush is the bench adjustment, so the CAD shows a nominal setting. The bench sets the rest from the
      trigger, not from a mark (Next steps).
14. **cad_sync (the twin re-read) was not run in session 2** (done in session 3, §9).
    - It refuses to run while SolidWorks has unsaved documents. After PX2's rebuild, 13 documents of parts this task
      never edited were flagged modified (rebuild re-solves: fastener spins, mirror and arm parts, the Sear after a no-op
      define).
    - Discarding them (`--discard-open`) was refused by this session's permissions. Saving files this task did not
      change is outside its scope. So the re-read goes to the next session.
15. **Until the re-read, the sims' input is `docs/sear_bush/searbush_asbuilt_spec.json`** (session 3: the re-read confirms it, §9).
    - It holds the rigid spec of the chosen design (`bush_twin.spec_path(..., rigid=True)`).
    - It adds rest −0.80°, the sear close stop at 4.83° and the spring 14 N·mm lower at the latch.
    - The CAD pocket matches its trigger outline within 0.0099 mm.
16. **Lobe step:** the sweep end is +2.8° (D3 4.9099 → 4.571, D6 1.493 → 1.198), so the wall between the lock-pin hole
    and the step thins from 0.220 to 0.120 mm. Its effect on making the part and on strength is not checked here; it is
    flagged for SEAR-CHK.

17. **As-built rows under a new design key (`l2cad_*`), not by editing session 1's input.** Session 1's
    `l2_v-0.52_c2.8_s-14.0` rows (21.5 µm) stay reproducible for the audit. The spec cache is keyed by design name, so a
    changed constant under the old name would have reused session 1's specs.
18. **The cad_sync reference is not accepted here, and the record stays in `audit_out/`.**
    - The guard's refusal mixes this task's parts with other tasks' (plate and arm materials, M2x10, StopPin2x24, the
      Tensioner, LeftCam): accepting only the sear group would leave the reference half old.
    - As the newest record in `data/cad_sync/records/` it would fail `test_cad_sync` (new parts not in the reference),
      as STOPS-CAD found. The task that accepts the reference reruns cad_sync and commits its record.
19. **Held value reported as −0.53° (17 samples), not −0.70° (16).** Both are the same physics; the sampling window
    (half the break) explains the difference (§9). The less favourable one is quoted.
20. **Trigger neck by scaling FE-TRIG, no new FE.** The section at the peak is unchanged (2.943 mm), the FE is linear
    in N_st (0.526 MPa/N at both of its loads), and the scaled peak keeps u ≤ 0.48 static and 0.54 in fatigue (§5).
21. **Bench sheet: the new set point replaces TRIG-HOLD's.** The rest −0.80° belongs to this design. At TRIG-HOLD's
    −0.33° the Ø7 bush's pull floor drops under 15 N, so leaving the old sheet would build a failing trigger. The sheet
    now gives the rest on the trigger (about 30° by the formula, 23° in the CAD) and TRIG-HW's −1.0° cap.
22. **The detent wire is brought to Gabriel as a question, not decided** (coordinator note 12-16: it changes a part's
    shape). Answered 12-16: (a), applied in session 4 (§10, Decisions 23-27).
23. **The notch is the old band swept 40° (session 4).** Alternatives: the wire's footprint alone (it leaves a 0.2 mm
    rim sliver beyond the wire's end), a second notch at the working angle (the bench sets the angle on the trigger, so
    its place is known only to about ±5°), a plain half-moon step (removes more). The sweep keeps the old notch's
    clearances to the wire (0.3 below, 0.2 above, the whole chord along it) at every angle from 0 to 40°, and is defined
    by the old edges and one 40° angle.
24. **Only the wire's band is swept; the other band stays as it was.** It is the top band only on the −y bush, where
    there is no wire. Sweeping both would make the two fans meet at the bush's thick side and leave a 0.2 mm spike of
    7075 at the bore edge. Gabriel: "nothing else changes".
25. **The profile closes on R3.5 about the axis, outside the OD.** The old ±4 ends would cross the other band's
    rectangle (two intersecting contours in one cut). R3.5 is 0.25 outside the OD and 0.21 clear of the other band.
26. **No new FE for the bush.** The notch is a 0.8 mm face feature on a lightly loaded part (FE-KNOB: 6.1 MPa outside
    the notch masks at 45 N; bearing 13.4 MPa by hand at the 150 N yank, against 250). FE-KNOB's field stays on the old mesh,
    like the twin's bush mesh, until the next mesh export (Next steps 4).
27. **The angle is dimensioned as the tooth's 140° (= 180° − 40°).** SolidWorks measures the angle between the two
    joined edges; the 40° of turn is its supplement. The geometry and the full definition are the same.
28. **Merge with main (12-16, after PINS-SIMPLE), resolved keeping both.** Conflicts in the bench sheet, the shopping
    list and its CSV, `cad_sim_deps.json` and `classification.json`; nothing in the CAD (PINS-SIMPLE's edits, 12-15
    22:13 and 12-16 05:54, were already in the assembly when sessions 2-4 edited and checked it).
    - **Bench sheet §3:** PINS-SIMPLE's rule (the limit is a rest angle; the marks follow each bush's measured offset,
      0.20 ± 0.03) is kept and its table recomputed for this design's rests: set point −0.80°, the 7° steps (−0.96° /
      −0.63° at 0.200) and never past −1.0° (`assumed`, TRIG-HW's formula 1.585 × e/0.200 × sin β). Merging the two
      exposed one interaction: on a 0.17 bush the formula needs 45.4° for the fallback and 47.9° for −1.0°, past the
      notch's clear range (−4° … +45°; the wire touches at about 47°, 0.002 mm³, 0.009 at 48°). The notch's edge does not
      move with the offset (`notch_sweep.py` with the bore at 0.17 / 0.20 / 0.23: identical volumes, the contact is at
      the swept band's end, not the bore). So the sheet adds **never past 45° of bush turn**: on a 0.17 bush the
      deepest rest is then −0.95° (formula), 0.05° short of −1.0°, where the worst build's creep is already 4.00°. The
      CAD needs about 7° less turn than the formula for the same rest, so on the real parts 45° is unlikely to be
      reached. Alternatives rejected: a wider notch (Gabriel's answer was 0 to 40° and "nothing else changes"), a
      tighter offset tolerance (PINS-SIMPLE's fit-on-assembly decision). PINS-SIMPLE's −0.67° limit (Decision 6 there)
      is TRIG-HOLD's for the Ø6 tire; for the Ø7 bush −1.0° is both TRIG-HW's cap and inside the creep limit (nominal
      3.58° at −1.0°, §9), so the reasoning of that decision gives −1.0° here.
    - **The offset does not change the detent click at a given rest:** the wire sits 0.204 − e sin β into the bolt's
      groove, and by the formula e sin β = 0.200 × |rest| / 1.585, so at −0.80° it is 0.103 mm and at −1.0° 0.078 mm
      for any offset (§10's numbers at 0.200). PINS-SIMPLE's overtravel bound (18.69° ≥ 18 with a 0.23 bush turned
      fully) covers every setting here.
    - **Line numbers:** both branches added a P35 and a K20. Main's stay (P35 sear plates, K20 the M2 × 10 BoltHold
      pivot, both audited); this task's become **P36** (the DIN 179 bush) and **K21** (the M2 washers), as PINS-SIMPLE
      renumbered its own line at its merge. P11: pin C at its bought 25 (PINS-SIMPLE) and the axle 2 × 10.3 (this
      task), 2 cuts, no grinding. The P23 row's unquoted comma (20 fields) is quoted. Order E is named in the all-orders
      line. PINS-SIMPLE's eccentric-bush assembly note now gives this design's rests and their marks by offset. Excel regenerated by `make_xlsx.py`: 39 parts, 21 kit screws, every price read back, all orders 159.08 €
      (unchanged: orders D and E are not counted).
    - `cad_sim_deps.json` keeps both M2 Washer (this task) and M2x10 (PINS-SIMPLE); `classification.json` both records.

## Next steps (after session 5: merge with main)
Done: the study (session 1), the CAD (session 2), the twin re-read, the sims' inputs (`l2cad_*`), TRIG-HOLD's seven
rows, STOPS-CAD's six cases and the Monte Carlo on the as-built geometry (session 3), and Gabriel's answer (a): the
eccentric bush's 40° notch, its interference sweep and a second re-read (session 4, §10). Nothing is open for this task.
1. **Lock-pin wall 0.12 mm** (Decision 16): for SEAR-CHK.
2. **cad_sync accept:** the task that re-validates the other flagged parts (plates, arm plates, Tensioner, LeftCam,
   LimbClampSpacer) reruns cad_sync, accepts the reference and commits its record. The sear group is re-validated by
   §9's rows; the bush's cylinders and pose did not change in session 4.
3. **FE-TRIG:** no re-run needed for this task (§5: the neck section is unchanged and the scaled peak passes). The
   regenerated pocket is the roller's clearance, not the block seat whose K-fillet FE-TRIG lists.
4. **Twin meshes:** the twin's 3D meshes (newest set `px2_2026-12-14`, TWIN-MESH, from the 12-14 STEP) and FE-KNOB's
   bush field predate this task, so they show the old sear, roller, trigger pocket and the straight bush notch until
   the next mesh export (the task of step 2). No latch simulation reads those shapes.

## Files
- `docs/sear_bush/bush_twin.py` (latch rows and Monte Carlo runner, `run` / `table` / `mcsum`), `bush_twin.json`,
  `mc_summary.json`
- `docs/sear_bush/hand_checks.py` → `hand_checks.json`; `docs/sear_bush/stop_trim.py` → `stop_trim.json`
- `docs/procurement/shopping_list.csv`, `screws_from_kits.csv`, `SHOPPING_LIST.md` (P22, P23, new P36 and K21 (numbered P35 and K20 before the 12-16 merge, Decision 28), S9
  replaced, order E); the Excel copy regenerated (`make_xlsx.py`, every price checked)
- Raw rows: `audit_out/sear_bush/rows.jsonl` (git-ignored)
- Session 4 (bush notch): `docs/sear_bush/notch_sweep.py` → `notch_sweep.json` (wire against the old and new notch by
  bush turn); `docs/sear_bush/reread_diff.py` → `reread_diff.json` (second re-read against session 3's); `docs/cad/SEAR-BUSH.md` (session 4 section); `data/cad_snapshots/2026-12-16_SEAR-BUSH.json` (EccentricBush
  and the sweep added); `docs/trigger_hw/bench_sheet.md` (step 6); record, guard and sweep logs in `audit_out/sear_bush/`
  (git-ignored)
- Session 3 (re-read): `docs/sear_bush/reread_check.py` → `reread_check.json`; `bush_twin.py` design key `l2cad_*`;
  `docs/trigger_hw/bench_sheet.md` (§2 steps 4 and 6, §3, tests 1 and 5); record and guard logs in
  `audit_out/sear_bush/` (git-ignored)
- Session 2 (CAD):
  - `docs/cad/SEAR-BUSH.md` (change log: every file, dimension, pose and interference number);
  - `data/cad_snapshots/2026-12-16_SEAR-BUSH.json` and its line in `classification.json`;
  - `data/cad_sim_deps.json` (M2 Washer: no sim use; Sear and TriggerLeft used_by);
  - `docs/sear_bush/searbush_asbuilt_spec.json` (the sims' input until the re-read);
  - `docs/sear_bush/cheek_lug_r20.py` → `cheek_lug_r20.json`.
