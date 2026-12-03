# TRIG-NUT handoff: the nut under the catch insert, glue at zero

**Status: needs_human (2026-12-03).** No option passes with today's nut outline. One option passes, but it needs two
things Gabriel has not approved:
- the nut becomes one hardened-steel part, bought like the insert;
- the small step beside the catch is reshaped, next to the sear's clearance cut.

The drawing table, corner list and checks table for CAD-D1 wait for that answer (section 6). Nothing in CAD, the twin or
DESIGN_LOCK was changed.

Labels:
- loads `simulated` (TRIG-FIX run maxima: N_ns 1039.6 N at 600 N, 895.8 N at 517 N, μ 0.30);
- stresses `assumed` (2D plane-strain FE, TRIG-MFG's solver and mesh rules, rigid frictionless contact, glue zero);
- statics hand numbers `assumed`. Nothing is measured.

Limits:
- 7075-T6: Sy 503 (max principal and von Mises);
- hardened tool steel 58–61 HRC: max principal ≤ 1000 MPa static at 600 N (Sut/2), ≤ 763.5 MPa at 517 N (infinite-life
  Goodman). Both are TRIG-03's insert limits, `assumed` Sut 2000.

## 1. Why every 7075 nut fails: where the catch load goes

The sear pushes the catch down, about 1040 N at 600 N μ 0.30. The pivot pin sits 6.9 mm inboard and 2 mm *above* the
catch-face plane. In a solid nut, the load reaches the pin by two paths:
- **P1, top path:** tension along the top of the nose, turning up at the **riser corner**. This is where the catch-face
  plane meets the 0.40 mm riser below the R1.05 boss-flank scallop, at local (−2.90, 0), B(−189.171, 13.819). From there
  it runs into the wall in front of the bore.
- **P2, lower path:** through the 7075 under the insert, around the inboard end of the insert pocket.

A glue-free insert cuts P1: the heel cannot carry tension into the hook. So everything goes through P2, and the pocket
end acts like the tip of a crack. In TRIG-MFG's own runs (`docs/trigger_mfg/mfg_nut_fe.json`, `runs.*_L2`, cells
> 0.1 mm from any contact node):
- TRIG-FIX nut (the validated layout): **2785 MPa** max principal / 2405 von Mises at the pocket end. TRIG-MFG reported
  this layout's lip at 566 MPa, but the pocket end is 4.9× worse and was never flagged.
- newD: 1228 MPa at the pocket end, 1530–1548 MPa at the shoulder relief.

The glued design only *looked* fine. P1 ran through the bond at the hook end, which is the 119–213 MPa bond peel
TRIG-CHK2 found.

So the riser corner carries the nose's top tension in any one-piece body. That is the governing point of every option
below.

## 2. Options compared (600 N μ 0.30; 517 N where it decides)

All rows come from `docs/trigger_nut/tn_compare.json`. Exclusions: maxima over the 14 sear positions × friction ±, cells
> 0.35 mm from the Hertz patch centre (R9a covers the contact) and > 0.3 mm from the pin arc. The B rows use TRIG-MFG's
rule: every gap set, > 0.1 / 0.3 mm from contact nodes.

| option | what physically changes | governing point | L1 → L2 (MPa) | limit | verdict |
|---|---|---|---|---|---|
| A0: TRIG-FIX nut, 7075 + insert | none (reference) | pocket end | 2785 (L2, TRIG-MFG) | Sy 503 | FAIL ×5.5 |
| A0′: newD (TRIG-MFG) | end-mill pocket | shoulder relief / pocket end | 1530–1548 / 1228 (L2, TRIG-MFG) | 503 | FAIL ×3 |
| **B: thicker 7075 section** | R8 periphery grown **+1.0 mm** under the catch (newD pocket kept) | pocket end / relief | 1034 → 996 (> 0.1 mm), 850 → 873 (> 0.3 mm) | 503 | **FAIL ×1.7–2**. Not buildable anyway: the nut already closes on the midarm with 0.30 mm least gap, equal to the relief clearance (TRIG-CHK2) |
| solid 7075, no pocket at all (bound for any 7075 nut) | catch in 7075, R0.4 riser fillet | riser corner | 1124 → 1104 | 503 | FAIL ×2.2 |
| **A: long steel catch part to the pivot pin** | steel from the catch over the pin; 7075 keeps the string head and locates | riser corner (in the steel) + 7075 coupling | ≥ 1104 (same steel path as C-R0.4); coupling 1180–1410 N (statics) | 1000 / 763.5 | **FAIL** (bounded by C below) |
| C-sharp: one-piece steel nut, today's outline | nut all steel, no insert | riser corner | 1865 (L1) | 1000 | FAIL |
| C-relief: R0.30 relief cut into the corner | material removed | relief bottom | 1579 (L1) | 1000 | FAIL |
| C-recess: catch-face plane recessed 0.8, R0.8 fillet | material removed | recess floor | 1253 (L1) | 1000 | FAIL |
| **C-R0.4: R0.4 fillet** (largest under the scallop) | 0.4 mm of steel added in the riser corner | riser corner | **1124 → 1104** (517 N: 951) | 1000 / 763.5 | **FAIL** +10 % / +25 % |
| C-ellipse 1.2 × 0.4 blend | blend added above the catch-face plane | blend–scallop junction | 990 → 1090 (517 N: 853 → 940) | 1000 / 763.5 | FAIL |
| **C-open: R1.0 fillet, scallop filled ≤ 0.18 mm** | the riser and the lower 1.0 mm of the R1.05 boss-flank scallop become one R1.0 blend | riser fillet / top of the filled scallop | riser **714 → 734** (517 N: 615 → 632); scallop-fill top kink 500 → **856** (517 N: 431 → 738), not converged | 1000 / 763.5 | **riser PASS** (27 % / 17 %); the fill's top kink must be blended smoothly (L2 at 3 % of fatigue, rising); **and** the sear must still clear (section 3) |

What changes between B and C:
- **B** keeps the slot, so it keeps the crack-like pocket end. Even 1 mm more aluminium than the midarm allows stays at
  2× Sy.
- **C** removes the slot. The load then takes P1, and only the outline at the riser decides.

The riser corner of today's outline caps the radius at R0.4: the 0.40 riser runs straight into the R1.05 scallop. TRIG-MFG
called that scallop a validated clearance and would not add even 0.03 mm into it. With R0.4 the corner is 10 % over the
static limit and 25 % over fatigue.

Sensitivity:
- Mesh L1 → L2 moves the C-R0.4 peak −2 %. The ellipse moves +10 %: its staircase is still converging upward.
- μ and the sear position: every governing maximum is at s 1.345, friction outboard. The 517 N rows scale with N_ns
  (0.862).
- No other input moves the riser peak by more than the 10–25 % gap to the limits.

## 3. The only route that passes, and what it needs

**One-piece nut in hardened tool steel, with the step beside the catch opened into an R1.0 blend (C-open):**
- **Outline:** unchanged except two places.
  - At the riser: the 0.40 riser and the lower part of the R1.05 boss-flank scallop above it (local s −3.08 … −2.90,
    z −1.43 … −0.40) are filled flush with the riser line. Then an R1.0 fillet, tangent to the catch-face plane at
    s −1.90 and to the riser line at z −1.00.
  - At the tip end: an R0.15 fillet where the R8 periphery meets the end-back chamfer.
- **Steel added into today's clearance:** ≤ 0.18 mm in the scallop. The fillet sits above the catch-face plane from s −2.90
  to −1.90, and 0.91 mm from the latched sear dowel at its innermost contact (s −0.015, dowel R1.5 centred 1.5 above the
  face; nearest point is the fillet's tangent point at s −1.90).
- **Kept:** catch face, R0.1 edge, nose, end-back chamfer, the pivot bore at z 16.0, the R8 periphery and the head with
  its string groove and slot.
- **Gone:** the insert, its pocket and every retention row. With no insert, the glue question disappears.

Before CAD, it must be proved that:
1. the sear and its dowel clear the new blend in every pose of closing, latching and release (the scallop is their
   clearance cut). Re-run TRIG-CHK2's closing (`docs/trigger_chk2/chk2v2_closing.py`) and TRIG-CHK1's latch rows on the
   modified outline;
2. the top end of the scallop fill (local s −2.99, z −1.43, where the fill meets the remaining scallop) is blended
   tangentially: with the plain fill it rises 500 → 856 MPa L1 → L2 at 600 N (738 at 517 N vs 763.5), an unconverged kink.
   The riser fillet itself converges (714 → 734 MPa);
3. the steel nut's thin sections and bore pass at 600 / 517 N;
4. R9a is re-read at the steel nut's width 6.60 (insert band was 6.56, so contact stress drops about 0.3 %).

Why not stop at C-R0.4 with a finite-life rating? It is 25 % over the infinite-life fatigue limit TRIG-03 set. Rating the
nut for a finite number of shots lowers a margin, which is Gabriel's call (section 0).

## 4. Functions of today's nut and insert (C-open, before → after)

| function | before (TRIG-FIX / newD) | C-open |
|---|---|---|
| catch face, R0.1 edge, nose, end-back chamfer, angles, pivots | insert (58–61 HRC) in 7075 | identical lines, now the nut itself (58–61 HRC) |
| R9a contact at the catch edge | 2883–2901 MPa at W 6.56 | W ≥ 6.60: ≈ 2875–2893 (hand scaling √(6.56/6.60), `assumed`) |
| insert retained in every in-plane direction, glue zero | hook, round end, shoulder, floors: 7075 fails behind them (section 1) | not needed: one part |
| insert replaceable, pocket milled to the best insert | yes | the whole nut is the spare (order 3) |
| nut closing on the real midarm eye (R12) | least gap 0.30 mm | bottom periphery unchanged: same gap; **closing and latching must be re-run for the riser blend** (section 3) |
| tip fatigue (insert tip on a 7075 floor) | 758.8 / 763.5 MPa at 517 N | tip is solid steel to the R8 periphery; re-check in the follow-up |
| nut thin sections (pocket to bore 1.87 mm) | pocket-end ligament | no pocket |
| made by Gabriel, flat, from 7075 | nut yes, insert bought | **nut bought** (steel); head features milled before hardening |
| mass | 7075 nut + steel insert ≈ 2.6 g (`assumed` densities) | ≈ 6.3 g. The twin does not model nut inertia; hand estimate of the extra kinetic energy at release ≈ 0.05 J of 11 J (0.5 %, `assumed`) |

## 5. Stale data files
- `data/cad_snapshots/trigger_v3_midarm_keepout.json` is built from `2026-11-30_trigger_zone_envelope.json`: the CAD R4.0
  eye and Ø3.1 bore, before CAD-C's R4.75 eye / Ø5.1 bore (`docs/cad/CAD-C.md`). TRIG-CHK2 checked both eyes and found
  the same least gap (0.300 / 0.2995 mm). Any closing re-run should load both, as TRIG-CHK2 did.

## 6. Drawing table, corner list, supplier note
These wait for Gabriel's answer. The C-open geometry is defined exactly in `docs/trigger_nut/tn_geom.py` (`SteelNutO`,
local frame of `docs/trigger_mfg/nut_geom.py`, B = C_NS + s·T_OUT − z·D_NS). The follow-up task turns it into the
CAD-D table once the latch re-check passes.

Draft supplier note (C-open): tool steel A2 or D2 (SKD11), hardened 58–61 HRC before final shaping.
1. Mill the head features (string groove r2.25 for |y| 0.99–2.9, ±3.4 flats at r2.75, the 3.0 slot with its R1.5 floor)
   in the annealed blank.
2. Harden, then grind to 6.60–6.65.
3. Wire-EDM the profile and the Ø3.000 H7 bore with skim cuts: catch face flat ≤ 0.005, R0.1 catch edge ±0.02.
4. Qty 3.

## Decisions
- **D1. Glue stays at zero, and no 7075 nut is proposed.** Every 7075 variant fails by 1.7–5.5× (section 2). That
  includes the solid nose with no pocket, the bound for any insert shape.
- **D2. Route A (long steel part to the pin) is ranked below C, not built.** The steel would carry the same top path
  around the riser corner as the one-piece nut, so it is bounded by C's 1104 MPa. On top of that, the 7075 must hand the
  string torque to the steel through a 1180–1410 N contact (statics, `assumed`), with fits deciding how it shares.
- **D3. Route B is closed.** It fails at 2× Sy even with 1 mm more aluminium than the 0.30 mm midarm gap allows.
- **D4. Stop for Gabriel rather than pick C-open.** C-open is the only option that passes, but it buys the whole nut
  instead of Gabriel machining it (manufacturing and money, section 0). It also changes the outline in the sear's
  clearance cut, which needs a latch re-check before it counts as passing.
  - Alternative 1: C-R0.4 with a finite-life fatigue rating, rejected here because it lowers a margin.
  - Alternative 2: letting the glue carry load, rejected here because the bond peels at 119–213 MPa (TRIG-CHK2).
- **D5. Limits for the steel nut.** TRIG-03's insert limits (1000 static at 600 N, 763.5 at 517 N) are reused unchanged
  rather than a new steel limit.

## Reproduce
```
python docs/trigger_nut/tn_compare.py      # all options, L1 and L2 where listed -> docs/trigger_nut/tn_compare.json (~15 min)
```
`tn_fe.py` is a copy-based extension of TRIG-MFG's solver: any polygons and contact faces, steel nut body as material 4.
`tn_geom.py` holds the option geometries. TRIG-MFG's files are not edited.
