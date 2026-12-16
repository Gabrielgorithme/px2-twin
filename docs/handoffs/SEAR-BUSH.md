# SEAR-BUSH: the sear roller becomes a stock DIN 179 drill bush (session 1, 2026-12-16)

## Plain summary (for Gabriel)
**The study is done and every gate passes. The CAD is not edited yet**: that is the next session (Next steps). Your
SolidWorks files are untouched.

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
  - the trigger's rest goes from −0.33° to −0.80° (the safety-stop bushes 30° down instead of 12°).
- **The sear spring, its jig and its kitchen-scale check are unchanged.**

**Old vs new, the gates** (simulated = latch twin; hand = hand calculation; limits in brackets):

| Gate | Today: Ø6 tire, rest −0.33° | New: Ø7 bush, rest −0.80° |
|---|---|---|
| Creep at 517 N μ 0.30, nominal (2-4°) | 3.66° | **3.37°** (simulated) |
| Creep, worst build (full Monte Carlo + nut face; ≤ 3.85 = 0.15° margin) | 4.14° (margin −0.14°) | **3.79°** (margin **0.21°**) (simulated) |
| Pull floor at 517 N μ 0.05, nominal (≥ 15 N) | 16.85 N | **17.22 N** (simulated) |
| Pull floor, worst build (≥ 15 N) | 15.07 N | **15.19 N** (simulated) |
| Pull cap at 600 N μ 0.30 (≤ 45 N) | 32.11 N | 32.13 N; worst 34.8 (simulated) |
| Hold R6 (≤ −2°, more preferred) | −5.32° | −4.63°; worst −4.06° (simulated) |
| Self-opening while held at the real 331 N μ 0.30 (< 0) | −0.39° | **−0.70°**; worst −0.30° (simulated) |
| Creep at the real 331 N μ 0.30 (feel; TRIG-HOLD judges R7 at 517/600 N) | 4.33° | **3.92°** (simulated) |
| Engagement R3 (0.8-1.0 mm) | 0.935 | 0.889; MC 0.844-0.939 (simulated) |
| R1 (≥ 1.0 mm) | 1.361 | 1.585; MC min 1.520 (simulated) |
| Capture, release, R4, R12 push, interference (2D) | pass | pass, every row (simulated) |
| Nut–sear contact R9a at 600 N, 1.3 mrad (≤ 3000 MPa) | 2883 MPa | 2905 MPa (simulated) |
| Roller on the 7075 block, 600 N: aligned / 1.3 mrad (shakedown 1162) | 901 / 1180 MPa | **833 / 1146 MPa** (hand) |
| Needle static safety s0 at 600 N (≥ today) | 3.23 | **3.33** (hand) |
| Roller axle bending at 600 N (pin_static 1200 MPa) | 455 MPa (u 0.38) | 824 MPa (u 0.69) (hand) |
| Axle at the real 408 N (pin_fatigue 700 MPa) | 309 MPa | 561 MPa (u 0.80) (hand) |
| Sear cheek tails that now carry the roller (Sy 655) | (centre plate) | 170 MPa (u 0.26) (hand) |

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
| Cheeks (2 x 1.75) | stop short of the roller | tail lug R2.5 round the axle, hulled to the R3.05 pivot boss (the old centre-plate tail outline, so the 2D outline is unchanged); Ø2 H7 hole reamed through both cheeks together |
| Washers | none | 2 x M2 (ISO 7089, 2.2 x 5 x 0.3) between the bush and the cheeks: bush end play 0.15-0.65, needle end play 0.45-0.93 (today 0.4) |
| Lobe trim (close stop) | sleeve swept to 0.0°: meets the sleeve at +1.915°, 3.326 mm², 1.328 deep | swept to +2.8°: meets it at **+4.768°**, 3.752 mm², 1.429 deep, 0.50 from the head (`stop_trim.json`) |
| Trigger rest | −0.33° (bushes 12° down) | **−0.80°** (30.3° down; TRIG-HW allows 39°) |
| Sear spring | 0.71-0.80 kg at 198.6° (closing 38.2-43.1 N·mm at the latch) | unchanged; closing at the new latch 24.2-29.1 N·mm |
| Latched poses (517 N, twin) | sear −0.05° / nut +0.32° (B2's rows give the same) | sear +2.8° / nut −1.34° |

**Unchanged:** the frozen steel nut and the release block, outlines and faces. Only the place where they touch moves
(R3 0.935 → 0.889). Also unchanged: the trigger outline (only its rest angle changes), the frame plates, pins C and
D, the STOPS-CAD nut stop and the sear spring.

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
- **Not yet checked in 3D:** the sear at +4.77° against the frame-side parts and the moved STOPS-CAD dowel, and the
  bush and washers between the cheeks. These go to the CAD step's interference detection (spec §3), before saving.

## 8. The review's other ideas (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md, model output, checked)
- **Cheeks as the fork (§5):** taken (L2). Its numbers checked: block "about 780 MPa" against 801 MPa at the same
  load (candidate 1) and 833 at the chosen design's; axle "695 MPa" against 732 MPa at 380 N and 824 at 427.7 N.
- **Pin C moved so the spring needs no re-bend (idea 7):** not taken. Design S already accepts the spring on a kitchen
  scale (TRIG-STOPS session 6), which catches the ±3° bend error the review worried about. Moving pin C would move a
  hole in the six frame plates STOPS-CAD just edited.
- **Ø2 spring pins for C and D (§4):** not part of the roller and not changed. Pin D is Ø3 since design S, and pin C
  is cut from P11 stock.
- **Plain roller (idea 8):** stays the documented fallback only (it fails creep above a journal friction of 0.07).

## Decisions
1. **Layout L2 (bush cut once to 6.0, cheeks as the fork) over L1 (8.0 bush as bought).**
   - L1's 8.0 bush is wider than the frozen 7.0 release block. Its contact would end on the block's face edges, an edge
     load on 7075 outside TRIG-NOBLOCK's model, and CAD-D3's trigger halves would need a relief beside the block.
   - L2 loads the block like today's roller and changes no trigger part.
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

## Next steps (session 2: apply to the CAD)
1. Zip every file to be saved to `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-16_SEAR-BUSH_run2.zip` and
   check it file by file. `mem_guard` ≥ 1.5 GB free commit before every save.
2. **Sear centre plate:** remove the fork (5.2 slot, 0.9 walls, Ø2 hole). Cut the tail at R3.8 round the axle.
3. **Both cheeks:** add the tail lug R2.5 round the axle at B(−201.8449, 0.6459), hulled to the R3.05 boss (the old
   centre-plate tail outline). Ø2 H7 hole; drawing note "ream through both cheeks together".
4. **Lobe trim:** TRIG-STOPS' trim is the sleeve's R3.45 circle (R3.25 + 0.2 running clearance), its centre swept about
   the sear pivot on R4.951 from the head contact (−33.98°) to the sweep end. Move the sweep end from 0.0° to +2.8°
   (`stop_trim.json` trim_shift_2.8: 3.752 mm², 1.429 deep). The trimmed lobe must meet the sleeve at +4.8 ± 0.1°,
   and the sear must reach +4.8° clear of the moved dowel.
5. **Parts:**
   - SearRoller → Ø7 x 6.0 bush with a Ø4 bore and 0.3 edges;
   - SearNeedle 4.8 → 5.8 (x 9);
   - SearRollerAxle 7 → 10.3;
   - two M2 washers 2.2 x 5 x 0.3.
6. **Trigger rest −0.80°:** the eccentric bushes 30° down; the CAD's stop-bolt position if it is modelled, and the
   bench sheet.
7. Interference detection on the trigger area over the sear swing (−34…+4.8°) and the trigger sweep. Then save.
8. Twin CAD re-read (cad_sync) for the changed parts. Then update the trigger sims' inputs: roller OD 7 and the axle,
   rest −0.80 (hold_twin / hw_twin REST), sear close stop 4.83, the sear spring at the latch. Re-run TRIG-HOLD's seven
   rows on the re-read geometry and compare them with §3.
9. Bench sheet: the bush cut step, the rest setting, and test 5's creep check unchanged at 4°.

## Files
- `docs/sear_bush/bush_twin.py` (latch rows and Monte Carlo runner, `run` / `table` / `mcsum`), `bush_twin.json`,
  `mc_summary.json`
- `docs/sear_bush/hand_checks.py` → `hand_checks.json`; `docs/sear_bush/stop_trim.py` → `stop_trim.json`
- `docs/procurement/shopping_list.csv`, `screws_from_kits.csv`, `SHOPPING_LIST.md` (P22, P23, new P35 and K20, S9
  replaced, order E); the Excel copy regenerated (`make_xlsx.py`, every price checked)
- Raw rows: `audit_out/sear_bush/rows.jsonl` (git-ignored)
