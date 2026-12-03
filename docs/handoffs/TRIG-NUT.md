# TRIG-NUT handoff: the trigger nut becomes one hardened-steel part (C-open), no insert

**Status: ready (2026-12-03).** Gabriel chose option (a) at 17:05: one-piece hardened tool-steel nut, bought (PCBWay /
JLCCNC quote), no insert. This follow-up finishes the geometry (tangent blend at the top of the scallop fill, exact tip
fillet), re-runs the stress checks L1 → L2 (L3 on the blend and the tip), re-runs TRIG-CHK2's closing on both midarm eyes
and TRIG-CHK1's latch rows on the new outline, and gives CAD-D1 its drawing table, corner list and the supplier note.
Every check passes; no latch line, angle or pivot moves. Sections 1–2 (why, options) are kept from the first pass.

Labels:
- loads `simulated` (TRIG-FIX run maxima: N_ns 1039.6 N at 600 N, 895.8 N at 517 N, μ 0.30; TRIG-CHK1 tolerance runs
  up to 1062.5 / 912.1 N);
- stresses `assumed` (2D plane-strain FE, steel E 210 GPa ν 0.29, W 6.55, pin arc fixed, glue absent: there is none);
- latch rows, closing and clearances `simulated` (2D latch twin, true runs at 517 / 600 N);
- geometry design values (`assumed`); hardness, material and limits `assumed`. Nothing is measured.

Limits (TRIG-03's insert limits, reused unchanged, Decision D5): hardened tool steel 58–61 HRC, Sut 2000 `assumed`:
max principal **≤ 1000 MPa** static at 600 N (Sut/2) and **≤ 763.5 MPa** at 517 N (infinite-life Goodman).

## 1. Why every 7075 nut fails: where the catch load goes (first pass, kept)

The sear pushes the catch down, about 1040 N at 600 N μ 0.30. The pivot pin sits 6.9 mm inboard and 2 mm *above* the
catch-face plane. In a solid nut the load reaches the pin by two paths:
- **P1, top path:** tension along the top of the nose, turning up at the **riser corner** (catch-face plane meets the
  riser, local (−2.90, 0), B(−189.171, 13.819)), then into the wall in front of the bore.
- **P2, lower path:** through the 7075 under the insert, around the inboard end of the insert pocket.

A glue-free insert cuts P1 (the heel cannot carry tension into the hook), so everything goes through P2 and the pocket
end acts like a crack tip: TRIG-FIX nut **2785 MPa** max principal at the pocket end, newD 1228 / 1530–1548 MPa
(`docs/trigger_mfg/mfg_nut_fe.json`). In any one-piece body, the riser corner carries the nose's top tension.

## 2. Options compared (first pass, kept; 600 N μ 0.30, 517 N where it decides)

From `docs/trigger_nut/tn_compare.json` (14 sear positions × friction ±, cells > 0.35 mm from the Hertz patch and
> 0.3 mm from the pin arc; B rows on TRIG-MFG's rule). The last row is this follow-up (`tn_final.json`).

| option | what physically changes | governing point | L1 → L2 (MPa) | limit | verdict |
|---|---|---|---|---|---|
| A0: TRIG-FIX nut, 7075 + insert | none (reference) | pocket end | 2785 (L2) | Sy 503 | FAIL ×5.5 |
| A0′: newD (TRIG-MFG) | end-mill pocket | shoulder relief / pocket end | 1530–1548 / 1228 (L2) | 503 | FAIL ×3 |
| B: thicker 7075 section | R8 periphery +1.0 mm under the catch | pocket end / relief | 1034 → 996, 850 → 873 | 503 | FAIL ×1.7–2; not buildable (0.30 mm midarm gap) |
| solid 7075, no pocket (bound) | catch in 7075, R0.4 riser fillet | riser corner | 1124 → 1104 | 503 | FAIL ×2.2 |
| A: long steel catch part to the pin | steel from catch over the pin | riser corner in the steel + coupling | ≥ 1104; coupling 1180–1410 N | 1000 / 763.5 | FAIL (bounded by C) |
| C-sharp: steel nut, today's outline | nut all steel | riser corner | 1865 (L1) | 1000 | FAIL |
| C-relief R0.30 | material removed | relief bottom | 1579 (L1) | 1000 | FAIL |
| C-recess 0.8, R0.8 | material removed | recess floor | 1253 (L1) | 1000 | FAIL |
| C-R0.4 fillet | 0.4 mm steel in the riser corner | riser corner | 1124 → 1104 (517 N: 951) | 1000 / 763.5 | FAIL +10 % / +25 % |
| C-ellipse 1.2 × 0.4 | blend above the catch-face plane | blend–scallop junction | 990 → 1090 | 1000 | FAIL |
| C-open (first pass) | R1.0 riser fillet, scallop filled flush to z −1.43 | riser / fill-top kink | riser 714 → 734; kink 500 → 856 (517 N: 738), not converged | 1000 / 763.5 | riser PASS, kink open |
| **C-open final (this task)** | as above, fill carried up to an **R1.0 tangent blend into the boss arc**, exact R0.15 tip fillet | riser fillet | **735 → 734 → 777** (L3 riser zoom; 517 N: **634 → 633 → 669**) | 1000 / 763.5 | **PASS**: envelope with tolerance 794 / 681, margins 21 % / 10.8 % |

## 3. The final nut (tn_geom.SteelNutT)

One part in hardened tool steel, 58–61 HRC, width 6.60–6.65 over the whole part (DESIGN_LOCK §3), pivot bore Ø3.000 H7
at B(−185.9867, 16.0000). The outline is today's TRIG-FIX nut outline (catch, nose, R8 periphery, closing reliefs, horn
trim, head) with the insert's catch lines and these changes, all material **added** (0.355 mm² at the riser, 0.003 mm²
at the tip; nothing removed):
1. **Riser line** (local s −2.8999, perpendicular to the catch face) filled flush over the R1.05 boss-flank scallop:
   ≤ 0.176 mm of steel into today's scallop.
2. **Riser fillet R1.0**, tangent to the catch-face plane at B(−190.1701, 13.7751) (s −1.90) and to the riser line at
   B(−189.2147, 14.8177).
3. **Blend R1.0** (new), tangent to the riser line at B(−189.2415, 15.4313) and to the boss arc (CAD-D row 9, centre
   B(−185.9582, 16.0068) R3.3268) at B(−189.2508, 15.5307). It replaces the 0.085 mm step at the top of the first-pass
   fill. The riser line meets the boss arc at only 6.1°, so the blend adds ≤ 0.004 mm of steel.
4. **Tip-end fillet R0.15** (concave), tangent to the end-back chamfer at B(−193.3249, 12.9301) and to the nut's R0.1
   tip-floor corner at B(−193.2822, 12.7778). It fills the 67° notch where the insert's chamfer met the 7075.

Kept, line for line: catch face, R0.1 catch edge, outboard nose end, end-back chamfer 0.25 × 45° (TRIG-MFG insert rows),
pivot bore, R8 periphery, closing reliefs, horn-tip trim, head with its string groove and slot.
Gone: the insert, its pocket, the hook, the slot under the hook and every retention row.

## 4. Checks (steel nut, no insert)

Stresses: `docs/trigger_nut/tn_final.json`. Every max is over the 14 sear positions (s −0.015 … 1.345) × friction ±,
μ 0.30. "Tolerance" applies TRIG-CHK1's loaded-path N_ns tolerance maxima (×1.022 at 600 N, ×1.018 at 517 N; the model
is linear) and the worst drawn radius (one-at-a-time runs).

| check | point | L1 → L2 (→ L3) 600 N | L1 → L2 (→ L3) 517 N | with tolerance (600 / 517) | limit | margin | verdict |
|---|---|---|---|---|---|---|---|
| **Riser fillet R1.0, max principal (governing)** | fillet surface, sear at s 1.345 | 735.3 → 734.2; riser zoom 730.8 → 735.0 → **776.5** | 633.6 → 632.6; zoom 629.7 → 633.3 → **669.1** | envelope × N_ns: **793.6 / 681.1** (R0.90: −1 %) | 1000 / 763.5 | **21 % / 10.8 %** | PASS |
| Blend R1.0 (old fill-top kink), max principal | tangent on the riser line | 284.8 → 341.0; blend zoom 269.1 → 341.8 → 304.4 | 245.4 → 293.8; zoom 231.9 → 294.5 → 262.3 | 349.3 / 299.8 | 1000 / 763.5 | 65 % / 61 % | PASS (first-pass kink 856 / 738 gone) |
| Catch face, > 0.35 mm from the Hertz patch centre | (0.99, 0.005) | 656.9 → 661.7 (zooms 651–656) | 566.0 → 570.2 | 676.3 / 580.5 | 1000 / 763.5 | 32 % / 24 % | PASS |
| Tip end and R0.15 tip fillet, max principal | chamfer near the nose end | 130.0 → 339.3 (L2 staircase step at the chamfer); tip zoom 127.9 → 131.9 → 133.5 | 112.0 → 292.3; zoom 110.2 → 113.7 → 115.0 | envelope 346.8 / 297.6 | 1000 / 763.5 | 65 % / 61 % | PASS |
| Tip fillet R0.15, von Mises (compression) | fillet surface | vm 1043.6 → 1193.4; zoom 1122.7 → 1086.5 → 1246.5 (least principal −1372 … −1514) | vm 899.2 → 1028.3; zoom 967.4 → 936.2 → 1074.0 | vm envelope 1274 / 1093 | compressive yield > 2000 (`assumed`) | > 35 % | reported, passes |
| Thin section: bore ligament (TRIG-CHK2 box), excl. 0.3 of the pin | blend / boss flank | 301.7 → 341.0 (the blend cell); zoom L3 310.1 | 260.0 → 293.8 | — | 1000 / 763.5 | 66 % / 62 % | PASS |
| Thin section: under the catch tip (TRIG-CHK2 box) | (−0.93, 0.85) | 116.6 → 119.3 | 100.5 → 102.8 | — | 1000 / 763.5 | 87 % | PASS |
| Thin section: closing relief zone A ligament | (−2.1, 3.8) | 28.1 → 28.3 | 24.2 → 24.4 | — | 1000 / 763.5 | 97 % | PASS |
| Bore wall to the outline (R11, Ø3.05 pin) | boss flank B(−189.282, 15.875) | 1.773 mm (insert design: 1.704 to the hook) | | | ≥ 1.5 | 0.27 mm | PASS |
| Bore: pin reaction and bearing (hand) | bore | pin reaction **1645.7 N** (FE, s 1.345); bearing 1645.7 / (3.0 × 6.60) = 83.1 MPa mean, 105.8 peak (cosine, `assumed`); net section of the two 1.77 walls 70.3 MPa × lug Kt 3 (`assumed`) = 211 MPa | 1418 N: 182 MPa | | 1000 / 763.5 | 79 % / 76 % | PASS |
| Bore edge, FE including the fixed-arc cells | end of the fixed pin arc | 839.0 → 998.1 (singular, rises with the mesh) | 722.9 → 860.0 | — | — | — | model artefact (rigidly fixed arc end), not a result; see the hand check |
| R9a catch edge contact, 1.3 mrad (TRIG-FIX chain) | catch face | 2812.5–2883.0 (12 runs re-read) | 2698.1–2765.6 | 2901 / 2780 (TRIG-CHK1 MC, unchanged) | 3000 | 3.9 % | PASS, unchanged |
| R9a at W 6.60 | contact length 6.60 − 2 × 0.10 edge break = **6.40**, the L_NS TRIG-CHK1 already used | | | | | | unchanged |

Note on the tip-fillet compression: it is the nose's lower fibre in compression at the R0.15 notch. TRIG-03's limits
are on tension (max principal). Hardened A2 / D2 at 58–61 HRC yields well above 2000 MPa in compression (`assumed`,
handbook range), so the 1247 MPa von Mises envelope (least principal −1514 MPa) is not a concern; in fatigue a cycle in
compression does not grow cracks. The tension at the tip is low (≤ 134 MPa converged). R0.10 instead of R0.15 changes
the peak by −0.7 % at L2 (1185.5 vs 1193.4; L1 could not resolve R0.10 and read +22 %).

Sensitivity (rule 2), each input once over its drawn range:
- riser fillet R1.0 → R0.90: 735.3 → 727.9 MPa (−1.0 %, the peak moves onto the fillet arc): negligible, checked;
- blend R1.0 → R0.90: 284.8 → 284.8 MPa (L1, 0.0 %): negligible, checked (the riser line meets the boss arc at 6.1°);
- tip fillet R0.15 → R0.10: tension 339.3 → 329.9 (L2), compression von Mises 1193.4 → 1185.5 (L2): negligible, checked;
- mesh: the structured grid gives a staircase boundary, and surface peaks scatter ±6 % between levels (riser
  735 → 776, blend 342 → 304). Every verdict uses the envelope over all meshes;
- N_ns over the tolerance runs: +2.2 % / +1.8 % (applied in the table);
- width 6.55 (FE) vs 6.60 (least drawn): −0.8 % on every stress, not taken (conservative);
- sear position and friction direction: every riser maximum at s 1.345 (outboard end), as in the first pass.

### 4.1 Latch and closing on the new outline (`docs/trigger_nut/tn_latch.json`)

The twin's nut profile is replaced by the steel outline (`tn_latch.steel_spec`, everything else TRIG-FIX's spec).

| re-run | runs | result on the steel outline | TRIG-CHK1 / TRIG-CHK2 on today's outline | verdict |
|---|---|---|---|---|
| TRIG-CHK2 closing, eye40 (CAD R4.0) and eye475 (R4.75 / Ø5.1), 517 / 600 N, μ 0.05 / 0.15 / 0.30 | 12 | captured 12/12, released 12/12, interference 0, min push 32.929°, nut at the rear stop −4.584°, N_ns 798.6–1012.3 N | identical (push 32.929°, −4.584°, N_ns within 0.1 N) | PASS, unchanged |
| Least nut–midarm gap over every closing pose | geometric | eye40 **0.300**, eye475 **0.2995** mm | 0.300 / 0.2995 | PASS (= 0.3 relief clearance), unchanged |
| TRIG-CHK1 nominal latch rows (517 / 600 N × μ 0.05 / 0.15 / 0.30 × μ_st 0.001 / 0.005, eye40) | 12 | capture, release, R1, R3, R4, R6, R7, R8 15.62–28.76 N, R8 cap, R12 push / interference, self-hold, R9a 0 and 1.3 mrad: **12/12 each** | every value within 0.1 (N, N·mm, MPa) or 0.0002°, no verdict changed | PASS, unchanged |
| R9a 2.0 mrad | 12 | 0/12, as before | 0/12 (TRIG-CHK1 Decision 1: judged at the 1.3 mrad chain) | unchanged |
| Sear (centre plate with the Ø1.5 lock pin, and the Ø3 nose dowel: the rings the twin uses; the cheeks lie outside the nut band) to the added riser / blend steel, every frame of all 24 runs, 10 sub-steps | 24 runs × ≈ 331 frames | least **0.864 mm** (latched, pull-away) | least gap to the whole riser zone: 0.7111 mm new vs 0.7113 today (same pose, catch-side outline unchanged) | PASS: never touches |
| Sear to the R0.15 tip fillet (0.0025 mm² of steel in the notch under the nose) | same | least **0.048 mm** (approach, nut 24.5°, sear at its −31° stop); R0.20: 0.042, R0.10: 0.059 | the dowel rides on the notch edges in the approach today too (0.000 mm to the tip outline, old and new) | PASS: never touches |
| Sear and nut angle sequence, eye40 600 N μ 0.30, frame by frame vs today's outline | 331 frames, approach → fire | sear ≤ 0.004°, nut ≤ 0.002° | — | the new steel never moves the sear |

## 5. Functions of the old nut and insert, before → after

| function | before (TRIG-FIX nut + insert, TRIG-MFG newD) | after (steel nut, C-open final) | kept? |
|---|---|---|---|
| Catch face, R0.1 catch edge, nose end, end-back chamfer, latch angles, nut pivot (bore z 16.0) | insert (58–61 HRC) in a 7075 pocket | same lines (TRIG-MFG insert rows 1–4 = drawing rows 1–4), now on the nut itself (58–61 HRC) | yes |
| Latch rules (capture, release, R1, R3, R4, R6, R7, R8, R12, self-hold) | TRIG-CHK1 nominal: all pass | same 12 runs: identical within 0.1 / 0.0002° | yes |
| R9a contact at the catch | 2883 / 2765.6 MPa at 1.3 mrad (600 / 517 N), L 6.40 | identical (L 6.60 − 2 × 0.10 = 6.40) | yes |
| Tilt control (1.3 mrad chain) | pins bonded into the nut / sear / trigger in place, H6 plate bores | same (hardened pin bonded into the hardened H7 bore) | yes |
| Nut closing on the real midarm eye | least gap 0.300 / 0.2995 mm, push 32.93° | identical | yes |
| Sear clearance at the riser / old scallop | 0.7113 mm (least, pull-away) | 0.7111 mm; the added steel 0.864 mm | yes |
| Nut under the catch carries the bending with the glue at zero | **fails**: 7075 lip 566 MPa (TRIG-FIX) / pocket end 2785 MPa vs Sy 503 | riser fillet 734 / 633 MPa vs 1000 / 763.5 | **restored** (it never passed) |
| Catch tip fatigue at 517 N | insert tip 755.3 MPa (glue zero; 764.5 in 1 of 60 wide-band runs) vs 763.5: 1.1 % | tip is solid steel to the R8 periphery: ≤ 297.6 MPa envelope with tolerance (115 converged) | yes, margin 1 % → 61 % |
| Insert retained in every in-plane direction, glue at zero | hook, round end, shoulder, floors (the 7075 fails behind them) | not needed: one part | n/a (function removed with its part) |
| Bond / glue | filler only (lock §3) | none | n/a |
| Thin sections | bore ligament 315 MPa (7075, Sy 503), bore wall 1.704 mm | bore ligament ≤ 341.8 MPa (vs 1000), bore wall 1.773 mm | yes, larger margins |
| Insert replaceable; pocket milled to the best insert | yes (order 5–10 inserts) | **lost**: the whole nut is the spare (order 3) | changed by Gabriel's choice (a) |
| Nut made by Gabriel, flat, from 7075 | yes (insert bought) | **lost**: nut bought; Gabriel's machining rule no longer applies to the nut (DESIGN_LOCK §3, 17:05) | changed by Gabriel's choice (a) |
| String groove and slot (head) | 7075, milled | same geometry, milled annealed then hardened; groove polished after hardening (supplier note) | yes |
| Corrosion | 7075 | tool steel rusts: D2 (12 % Cr) preferred over A2; light oil | changed, handled |
| Mass | 7075 nut + insert ≈ 2.6 g (`assumed`) | 115.3 mm² × 6.60 × 7.7 g/cm³ ≈ **5.9 g** (`assumed`, head cuts not subtracted) | heavier; the twin does not model nut inertia, extra release energy ≈ 0.05 J of 11 J (0.5 %, `assumed`, first pass) |

No function is lost except the two that Gabriel's choice removes on purpose: the replaceable insert and home machining
of the nut.

## 6. Drawing table for CAD-D1 (steel nut, no insert), CAD-D format

Frame B, rest pose (latched spec pose), mm. Closed chain in CAD-D's nut order and direction (clockwise); arcs carry
centre, R and signed sweep. Full table (59 rows): `docs/trigger_nut/tn_drawing_table.json`. Rows 9–57 are CAD-D's nut
rows 10–58 unchanged (`docs/cad/CAD-D/trigfix_lines_arcs.md`; fitted within 0.005 mm, snap them to the NutV2 CAD edges
per CAD-D §3.1). CAD-D rows 1–8 are replaced and row 59 is trimmed:

| # | type | start B (x, z) | end B (x, z) | centre B | R | sweep ° | feature |
|---|---|---|---|---|---|---|---|
| 1 | line | (-193.3249, 12.9301) | (-193.4882, 13.0798) |  |  |  | end-back chamfer 0.25 x 45 deg (from the tip fillet tangent) |
| 2 | line | (-193.4882, 13.0798) | (-193.5079, 13.5292) |  |  |  | outboard nose end |
| 3 | arc | (-193.5079, 13.5292) | (-193.4123, 13.6335) | (-193.4080, 13.5336) | 0.1 | -90.04 | catch edge R0.1 (convex) |
| 4 | line | (-193.4123, 13.6335) | (-190.1701, 13.7751) |  |  |  | catch face (flat, ground/skimmed) |
| 5 | arc | (-190.1701, 13.7751) | (-189.2147, 14.8177) | (-190.2137, 14.7741) | 1.0 | 90.0 | riser fillet R1.0 (concave) |
| 6 | line | (-189.2147, 14.8177) | (-189.2415, 15.4313) |  |  |  | riser line (fills the old R1.05 scallop flush) |
| 7 | arc | (-189.2415, 15.4313) | (-189.2508, 15.5307) | (-190.2405, 15.3876) | 1.0 | 5.72 | blend R1.0, riser line to boss arc (concave) |
| 8 | arc | (-189.2508, 15.5307) | (-189.2211, 16.6721) | (-185.9582, 16.0068) | 3.3268 | -19.75 | boss-flank arc (CAD-D row 9, trimmed at the blend) |
| 58 | arc | (-193.2801, 12.7156) | (-193.2822, 12.7778) | (-193.1862, 12.7499) | 0.1 | -36.27 | tip-floor corner R0.1 (CAD-D row 59, trimmed at the tip fillet) |
| 59 | arc | (-193.2822, 12.7778) | (-193.3249, 12.9301) | (-193.4263, 12.8195) | 0.15 | 63.64 | tip-end fillet R0.15 (concave) |
| 9–57 | | | | | | | CAD-D nut rows 10–58, unchanged |

Checks: closure 0.0000 mm; area 122.367 mm² (FE outline 122.381); Hausdorff to the FE outline 0.0093 mm, at the
chamfer–nose-end corner where the twin's polygon carries a small rounding and the drawing keeps the insert's sharp
corner (edge break 0.05). New joints (rows 4/5, 5/6, 6/7, 7/8, 58/59, 59/1) are all tangent (turn < 2°).
Pivot bore: Ø3.000 H7 (+0.010 / 0) at (−185.9867, 16.0000). Width 6.60–6.65.
Head features (3D, not in the profile): string groove r2.25 about B(−184.1053, 25.0831) for |y| 0.99–2.9 with the
Fillet4 R0.5 roll-out, and the 3.0 slot (walls y ±1.5, R1.5 floor), from the NutV2 CAD (`docs/cad/CAD-12_latch_read.md` §5).

### 6.1 Corner list (steel nut)

| corner | type | radius | rule / why |
|---|---|---|---|
| Riser fillet (row 5) | internal | R1.0 ±0.05 | governing stress point; R0.90 checked (−1 %) |
| Blend riser line → boss arc (row 7) | internal | R1.0 ±0.1 | replaces the fill-top kink; insensitive (6.1° joint) |
| Tip-end fillet (row 59) | internal | **R0.15 ±0.05** | R0.10: −0.7 % on the peaks (L2); R0.20 keeps 0.042 mm to the sear dowel in the closing approach. A wire ≤ Ø0.25 cuts R0.15 (R ≥ wire radius + spark gap) |
| Second boss-flank scallop (row 9) | internal | R1.055 | unchanged CAD-D row 10 |
| Catch edge (row 3) | convex | R0.1 ±0.02 (R0.05–0.20 allowed, TRIG-MFG) | latch line |
| Outboard nose end / end-back chamfer (rows 1/2) | convex | sharp, break ≤ 0.05 | not a contact face |
| Catch face to the side faces (along y) | convex edge | **0.05–0.10 × 45°** max | R9a contact length 6.40 = 6.60 − 2 × 0.10 |
| Every other convex profile edge, both faces | convex | break 0.05–0.10 | handling, no stress point |
| Other joints of the fitted CAD-D chain that turn > 2° (list in `tn_drawing_table.json` `checks`) | facets of CAD-D's line/arc fit of the NutV2 curves | as the NutV2 CAD | snap to the CAD edge (CAD-D §3.1); the FE ran on the same outline, so none of them is a stress point (upper wall ≤ 239 MPa, zone A ≤ 28 MPa) |

The wire-EDM internal-radius rule replaces Gabriel's end-mill rule (R ≥ 1.1 / 0.6) for this part only: the nut is
no longer machined by Gabriel (DESIGN_LOCK §3, 17:05).

## 7. Supplier note (PCBWay / JLCCNC quote, qty 3)

**Part:** PX2 trigger nut (catch), one piece, hardened tool steel. Qty **3**.

**Material** (in order of preference; any one is acceptable):
1. **D2 / SKD11 / Cr12Mo1V1 / 1.2379** (the common Chinese die steel; 12 % Cr, best rust and wear resistance);
2. **A2 / SKD12 / 1.2363** (tougher, a little less wear-resistant);
3. DC53 or equivalent cold-work steel that reaches the hardness.
Hardness **58–61 HRC** after hardening and tempering (vacuum hardening preferred, double temper; for D2 a sub-zero step
if the shop normally does it). Please state the steel grade and send the hardness reading (HRC, on a face) with the parts.

**Process order:**
1. Annealed blank, oversize on the profile (≥ 0.3 per side) and on the thickness (≥ 0.2 per face).
2. In the annealed blank: mill the head features (string groove r2.25 with its R0.5 roll-out, slot 3.0 wide with the
   R1.5 floor) and drill a wire start hole Ø1.0–1.5 inside the Ø3 bore.
3. Harden and temper to 58–61 HRC.
4. Surface-grind both faces to **6.60–6.65**, parallel within 0.005, flat within 0.005.
5. Wire-EDM the whole profile and the Ø3 bore in **one set-up**, rough cut plus **at least 2 skim cuts** (no recast layer
   on the catch face).
6. Polish the string groove (Ra ≤ 0.4 µm, no sharp edge at its exits); break edges as on the drawing; light oil.

**Critical dimensions and tolerances** (the bore centre and the ground faces are the datums):
| feature | tolerance |
|---|---|
| Pivot bore Ø3.000 | **+0.010 / 0 (H7)**, perpendicular to the faces 0.005, Ra ≤ 0.8 |
| Catch face (row 4) | flat within **0.005**; position to the bore centre ±0.02; perpendicular to the faces 0.005 (wire verticality); Ra ≤ 0.4 |
| Catch edge R0.1 (row 3) | **±0.02**, smooth tangent to the catch face, no burr |
| Outboard nose end, end-back chamfer (rows 1–2) | ±0.02 |
| Riser fillet R1.0, blend R1.0 | ±0.05 / ±0.1, tangent, no step |
| Tip-end fillet R0.15 | **±0.05** (wire ≤ Ø0.25) |
| Rest of the profile | ±0.02 |
| Thickness | 6.60–6.65 |
| Edge breaks | catch face side edges 0.05–0.10 × 45° max; other edges 0.05–0.10 |
| Hardness | 58–61 HRC |

**Files for the quote:** STEP of the nut (CAD-D1 makes it from section 6) and a PDF drawing with the table above, the
datums and the hardness note (CAD-D1). A DXF of the profile helps the wire-EDM quote.

## 8. Superseded data
- TRIG-MFG's insert and nut-pocket rows (`docs/trigger_mfg/drawing_table.json`, parts "insert" and "nut pocket"), its
  newD pocket and its insert retention rows: replaced by section 6 for CAD-D1. The insert's catch lines live on as
  drawing rows 1–4. TRIG-MFG's trigger halves, release block, dowel and trigger-pocket rows stay as they are.
- CAD-D §3.3 (nut catch insert) and the insert / pocket / slot / hook lines of CAD-D §3.2: replaced (no insert).
- First-pass C-open (`tn_geom.SteelNutO`, fill to z −1.43 with a 0.085 step): replaced by `SteelNutT` (tangent blend).
- First-pass R9a "≈ 2875–2893 at W 6.60 (hand scaling)": wrong; R9a was already computed at L 6.40 = 6.60 − 2 × 0.10,
  so it is unchanged (2883 MPa at 600 N, 1.3 mrad).
- `data/cad_snapshots/trigger_v3_midarm_keepout.json` is still built from the R4.0 eye envelope; the closing re-run loads
  both eyes, as TRIG-CHK2 did.

## Decisions
- **D1. Glue stays at zero, and no 7075 nut is proposed** (first pass). Every 7075 variant fails by 1.7–5.5× (section 2).
- **D2. Route A (long steel part to the pin) ranked below C, not built** (first pass): bounded by C's riser corner.
- **D3. Route B closed** (first pass): 2× Sy even with 1 mm more aluminium than the midarm allows.
- **D4 (first pass). Stopped for Gabriel; he chose (a), the one-piece bought steel nut (12-03 17:05).**
- **D5. Limits for the steel nut:** TRIG-03's insert limits (1000 static at 600 N, 763.5 at 517 N, max principal) are
  reused unchanged.
- **D6. Blend shape: an R1.0 arc tangent to the riser line and the boss arc, the fill carried up to it.**
  The blend peak is 342 MPa at worst (first-pass kink: 856).
  Alternatives: (i) end the fill at z −1.43 with a local blend into the remaining scallop (keeps 0.085 mm more of
  today's scallop void but leaves an S-curve whose upper bend sits on the sear's old clearance cut); (ii) a larger radius
  (R2.0). Chosen because it removes the step completely, adds no steel beyond the first pass's 0.176 mm maximum, and the
  sear still clears it (section 4.1). R2.0 changes nothing measurable (the joint turns 6.1°).
- **D7. Tip-end fillet R0.15 ±0.05.** It fills the notch left where the insert's chamfer met the 7075. The stress does
  not depend on it (R0.10: −0.7 % at L2). The upper limit is set by the sear's closing approach: the nose dowel rides
  over this notch and passes 0.048 mm from the R0.15 fillet (0.042 at R0.20, 0.036 at R0.25).
- **D8. Wire-EDM internal-radius rule for the nut instead of Gabriel's end-mill rule.** The nut is bought (Gabriel's
  choice (a)); the smallest internal radius is R0.15, which a Ø0.20–0.25 wire cuts.
- **D9. R9a at W 6.60 is unchanged, not 0.3 % lower** (correcting the first pass): TRIG-CHK1's R9a already used the
  6.40 contact length of a 6.60 part with 0.10 edge breaks.
- **D10. Bore checked by hand, not by the FE's bore cells.** The FE fixes the pin arc rigidly, so the stress at the arc
  end is singular (839 → 998 MPa L1 → L2). The ligament outside 0.3 mm of the arc and the hand bearing check are
  reported instead.
- **D11. Material order D2 → A2 → DC53 in the supplier note.** D2 is what the cheap Chinese shops stock (SKD11 /
  Cr12Mo1V1) and resists rust; all three reach 58–61 HRC. The limits assume Sut ≥ 2000 MPa, which all three meet at
  that hardness (`assumed`); the hardness reading is requested with the parts.
- **D12. Verdicts on the envelope of all meshes.** The structured grid's staircase boundary makes surface peaks
  scatter ±6 % between levels (riser 735 → 735 → 777 on its zoom). Each verdict uses the largest value on any mesh times
  the tolerance factor. The governing margin is 10.8 % (riser fillet, 517 N fatigue). A further +5.6 % step would leave
  ≈ 5 %.
- **D13. Clearance measured against the rings the twin uses for the sear** (centre plate with the lock pin, and the nose
  dowel). The sear's cheeks sit at |y| 3.5–5.25, outside the nut (|y| ≤ 3.33), so they never meet it. A first count
  that included the cheeks was wrong and is not used.

## Reproduce
```
python docs/trigger_nut/tn_compare.py     # first pass: all options -> tn_compare.json (~15 min)
python docs/trigger_nut/tn_final.py       # final nut: L1/L2 (+ L3 zoom), tolerance runs -> tn_final.json (~20 min)
python docs/trigger_nut/tn_latch.py run   # 12 closing + 12 latch runs on the steel outline -> audit_out/trigger_nut/
python docs/trigger_nut/tn_latch.py tables   # -> tn_latch.json
python docs/trigger_nut/tn_drawing.py     # drawing table and corner checks -> tn_drawing_table.json
```
`tn_fe.py` is a copy-based extension of TRIG-MFG's solver; `tn_geom.py` holds the geometries. TRIG-MFG's files are not
edited.
