# TRIG-GLUE: can an adhesive make a 7075 nut with a steel catch piece work? (2026-12-03)

## 1. Verdict

**Not feasible.** No joint geometry keeps the glue in shear and compression only, and none keeps it under any epoxy
allowable. That includes the raw datasheet strength with no knockdown at all. The glue also cannot be made fail-safe:
in every geometry, losing the bond lets either the steel piece or the string head move freely. The bought one-piece
steel nut (Gabriel's option a, C-open) stays the design.

In plain words: the steel catch is pulled *off* the aluminium, not pushed onto it. The catch load reaches the pivot
pin by a "hook" path along the top of the nose (TRIG-NUT P1), and that path is in tension. To use a 7075 nut at all,
the steel piece must carry that tension and hand it to the aluminium somewhere. Wherever the hand-off happens, the
glue line opens (peel) and slides (shear) at 10–100 times what an epoxy can hold.

Margins in the best case (600 N, μ 0.30, every sear position, bond line 0.05–0.20 mm, modulus 1.6–3.0 GPa):
- **peel:** 64–191 MPa against an allowable of 1 MPa;
- **shear:** 50–97 MPa against 2.4 MPa design, 8.1 MPa static, 24.1 MPa raw datasheet (DP460, MEK/abrade/MEK).

The steel piece itself also fails in every option (1048–2286 MPa vs 1000 / 763.5): a piece thin enough to leave room
for aluminium is thinner than the one-piece nut.

Labels:
- loads `simulated` (TRIG-FIX run maxima, N_ns 1039.6 N at 600 N, 895.8 N at 517 N, μ 0.30);
- stresses `assumed` (2D plane-strain FE, linear adhesive layer);
- adhesive strengths are datasheet typical values (`assumed` for this joint); knockdowns `assumed`.
- **Nothing is measured.**

## 2. Why: where the load must go

From TRIG-NUT (`docs/trigger_nut/tn_compare.json`, C-open outline, one material):
- the nose top (catch-face plane) runs at 678–688 MPa max principal at 600 N;
- the riser blend runs at 714–734 MPa.

Both are above 7075's Sy of 503. In a linear body with given loads, this stress does not depend on the material. So no
7075 may sit in the top of the nose, and the steel must carry P1 from the catch round the riser. The only open
question is where the steel hands the load to the 7075. Three geometries span the possibilities in the spec:
- hand it over close to the catch (G1);
- spread it over a long lap (G2);
- never hand it over, and carry it to the pin in steel (G3; the string load then crosses the glue instead).

Outline: the C-open outline of the bought nut, so that the catch face, R0.1 edge, nose, angles and pivot are
identical. It carries the same latch re-check condition as option a; with today's TRIG-FIX outline, the steel riser
fails anyway (TRIG-NUT C-R0.4, 1104 MPa). Every pocket keeps ≥ 1.5 mm of 7075 to the bore (R11) unless the steel holds
the bore.

| option | steel piece (local s, z; mm) | where P1 goes | where P2 goes | glue faces |
|---|---|---|---|---|
| **G1 cap** | catch face to the riser blend, 1.2 deep, inboard face s −3.05 | steel to the riser, then into the 7075 through the inboard face | steel floor → 7075 under it | inboard face 2.63 mm, floor 4.17 mm |
| **G2 long lap** | as G1 but 2.3 deep, plus a 3.95 mm tail under the bore (z 1.1–2.3) | steel, handed over along the tail (double lap) | steel → 7075 floor 7.5 mm | inboard face, tail top 3.92, floor 7.52, tail end |
| **G3 steel to the pin** | catch to the bore and round it (s −8.4…1.6, z −4.3…1.2) | steel straight to the pin | steel to the pin; lower 7075 nose glued under it | head face 6.0 (carries the string load), head side 5.5, floor 9.5 |

The bond is its own elastic layer: t_b 0.05 / 0.10 / 0.20 mm, E_a 1.6 / 3.0 GPa, ν 0.38, ≥ 5 element rows across it.
Model: `docs/trigger_glue/tg_fe.py`, a copy-based extension of TRIG-NUT's `tn_fe.py`, with the same load model,
element and mesh levels.

## 3. Checks table

Source: `docs/trigger_glue/tg_study.json`.
- Every row is the maximum over the 14 sear positions, both friction directions and 600 / 517 N.
- Bond values drop cells within one bond thickness of a face end. Values at the ends are higher.
- Metal values drop cells within 0.35 mm of the Hertz patch centre and 0.3 mm of the pin arc (TRIG-NUT rule), and
  within 0.1 mm of a joint corner.
- σ_n > 0 is tension (peel).
- Nominal adhesive: t_b 0.10, E_a 3.0. The spread column is min–max over the six (t_b, E_a) pairs at L1.

| option | check | L1 → L2 (nominal), 600 N | 517 N (L2) | spread, 600 N (L1) | allowable | verdict |
|---|---|---|---|---|---|---|
| G1 | bond peel, inboard face (tension over 88–93 % of it) | 176.3 → 176.4 | 152.0 | 140–188 | 1.0 | **FAIL ×176** |
| G1 | bond shear, floor | 89.2 → 90.6 | 78.1 | 62–97 | 2.4 (517 N) / 8.1 (600 N) | **FAIL ×11–32** |
| G1 | bond compression, floor | 184 → 181 | 156 | 141–208 | 20 | FAIL ×9 |
| G1 | load the glue carries: inboard face in tension / floor in shear | 1085–1500 N / 790–1250 N | — | — | — | the glue is the load path |
| G1 | steel max principal, riser blend (s −2.81, z −0.55) | 1450 → 1365 | 1176 | 1338–1934 | 1000 / 763.5 | **FAIL** |
| G1 | 7075 max principal, pocket floor corner (square in the mesh, not converged) | 520 → 652 | 562 | 322–1226 | 503 | FAIL |
| G2 | bond peel, inboard face (tension over its whole length) | 186.1 → 186.2 | 160.5 | 162–191 | 1.0 | **FAIL ×186** |
| G2 | bond shear, inboard face | 84.9 → 86.2 | 74.3 | 68–94 | 2.4 / 8.1 | **FAIL ×11–31** |
| G2 | steel max principal, riser blend | 1542 → 1447 | 1247 | 1363–2286 | 1000 / 763.5 | **FAIL** |
| G2 | 7075 max principal, tail end (s −7.1, z 1.0) | 412 → 575 | 495 | 322–696 | 503 | FAIL |
| G3 | bond peel, floor under the steel (z 1.2) | 91.3 → 91.0 | 78.4 | 74–95 | 1.0 | **FAIL ×91** |
| G3 | bond peel, string-head face (z −4.3, 90–100 % in tension, 800–880 N pulling it open) | 40.3 → 40.5 | — | 39–42 | 1.0 | **FAIL ×40** |
| G3 | bond shear, floor | 88.4 → 89.8 | 77.4 | 58–97 | 2.4 / 8.1 | **FAIL ×11–32** |
| G3 | steel max principal, nose top (s −2.1…−2.2) | 1295 → 1216 | 1048 | 1179–1760 | 1000 / 763.5 | **FAIL** |
| G3 | 7075 max principal (head, away from the string point) | 331 → 340 | 293 | 331–348 | 503 | pass |

Notes:
- **Convergence.** Bond peel and shear move by less than 2 % from L1 to L2 (they are face averages away from the
  ends). The steel moves −5 to −6 %. The 7075 pocket corners rise (520 → 652, 412 → 575): they are square in the mesh
  and R0.6–R1.1 on the drawing, so they are not converged. They do not decide the verdict.
- **The string-groove point.** The string force is applied at three nodes. The 7075 von Mises there (1257 → 3428 MPa)
  is a point-load artefact, the same in every option, and is not reported as a 7075 stress.
- **Sensitivity (rule 2).** Over its real band (0.05–0.20 mm, 1.6–3.0 GPa), the adhesive moves peel by −20 / +7 % and
  shear by −30 / +10 %. The thinner and stiffer the line, the higher the stress. A thicker line lowers the glue stress
  but loads the steel more (G1 steel 1338 → 1934). Every governing value stays at least 2× (shear against the raw
  datasheet strength) to 190× (peel) over its limit. No input comes within 10 % of a limit, so no further sweep was
  run. Sear position and friction direction: the maxima sit at s 1.345 for steel, and at either end for the bond.
- **The verdict does not depend on the knockdowns.**
  - Against the raw DP460 strength, 24.1 MPa (MEK/abrade/MEK, 23 °C), the shear is still 2.1–4× over in every option.
  - Against DP460's etched-aluminium best, 31.0 MPa, it is still 1.6–3.1× over.
  - Peel is over any value.

## 4. Bond lost: is it fail-safe?

**No.** Each joint was solved with the adhesive debonded everywhere: every former glue cell carries compression normal
to its face only, frictionless, no tension. Runs: 600 N, μ 0.30, sear positions −0.015 and 1.345, friction both ways.
Source: `tg_study.json`, `lost`.

| option | what holds the steel piece with the glue gone | result | fail-safe? |
|---|---|---|---|
| G1 | floor (down), inboard wall (inboard). Nothing stops it sliding outboard or lifting. | Friction outboard: the piece slides out without limit (FE relative motion > 900 mm on the regularising stiffness, i.e. unrestrained). Friction inboard: held, but the inboard wall bears 316–430 MPa (bearing allowable 250) | **No.** Under the sear's outboard drag, the catch piece walks out with the sear, and the nut is then free to turn: the string can release on its own |
| G2 | as G1; the tail slot guides it outboard | Unrestrained outboard (> 500 mm); tail-top 7075 contact 3.9–5.8 GPa (edge contact) | **No** |
| G3 | the steel is on the pin (held). The 7075 string head is held only by the glue | Head face 3.5 % in contact: the string pulls the head off (> 700 mm) | **No.** The string groove leaves with the head: an unintended release |

Making it fail-safe means capturing the steel in every in-plane direction with 7075 features: hooks, lips, a chamfer
under the tip. That is the TRIG-FIX / TRIG-MFG / TRIG-MFG-B family, and TRIG-NUT showed it fails in the 7075 by
1.7–5.5× Sy with the glue at zero (pocket end 2785 MPa, newD 1228–1548, design B 1084). The bond-lost case *is* that
case. So an adhesive design either fails its glue (bonded) or fails its 7075 (debonded). It cannot be both strong and
fail-safe.

## 5. Functions of today's nut and insert, and what the glued options keep

| function | today (TRIG-FIX / newD) | bought steel nut (C-open) | best glued option (G3) |
|---|---|---|---|
| catch face, R0.1 edge, nose, end-back chamfer, angles, pivot bore z 16.0 | insert 58–61 HRC in 7075 | same lines, one steel part | same lines (steel piece) |
| R9a contact at the catch edge | 2883–2901 MPa at W 6.56 | ≈ 2875–2893 at W 6.60 | same as the steel nut if the piece is ≥ 6.60 wide |
| catch body strength (static 1000 / fatigue 763.5) | 7075 fails 2785 (pocket end) | riser 734 / 632 (pass) | steel 1216 / 1048: **FAIL** |
| piece retained with the glue at zero | 7075 hooks: 7075 fails | one part: n/a | **not retained** (section 4) |
| glue only in shear / compression | no (TRIG-CHK2 peel 119–213 MPa) | no glue | **no** (peel 74–95 MPa) |
| closing on the midarm (least gap 0.30) | outline | bottom periphery unchanged | outline unchanged (same as option a) |
| 7075 machinable flat (≥ R1.1, R0.6 min, one set-up) | yes | n/a | yes: rectangular through-pockets, R1.1 corners, steel chamfered to clear them |
| R11 pocket to bore ≥ 1.5 | 1.87 | n/a | G1/G2 1.53 / 1.54; G3 n/a (steel holds the bore) |
| made by Gabriel | nut yes, insert bought | bought | piece **bought** (wire EDM: R1.0 blend, R0.1 edge, Ø3 H7 bore in G3); 7075 home-made |
| mass | ≈ 2.6 g | ≈ 6.3 g | ≈ 4–5 g (`assumed`) |

The steel piece cannot be ground at home from flat stock. It needs the C-open blend and the R0.1 edge, and in G3 the
bore. That is the same wire-EDM work as the bought nut.

## 6. The adhesive and its allowable

The three adhesives below are easy to buy. Values are as printed on the manufacturers' sheets; all are `assumed` for
this joint.

| adhesive | lap shear on aluminium, 23 °C | hot strength | peel | modulus / Tg | bond line | source |
|---|---|---|---|---|---|---|
| **3M Scotch-Weld DP460** | 4500 psi = **31.0 MPa** etched; **3500 psi = 24.1 MPa MEK/abrade/MEK**; 3200 psi Oakite degrease (ASTM D1002, 2024-T3, 0.13–0.20 mm line) | 700–2500 psi (4.8–17 MPa) at 82 °C | T-peel 60 piw (10.5 N/mm) etched Al; 25 piw on MEK/abrade steel | modulus not given | 7 mil (0.18 mm) for shear data | 3M TDS DP460 Off-White / NS: https://DragonPlate.com/Images/uploaded/PDFs/3m%20DP460NS_Data_Sheet.pdf ; https://multimedia.3m.com/mws/media/66122O/3mtm-scotch-weld-tm-epoxy-adhesive-dp460-ns-and-off-white.jpg |
| **Loctite EA 9466** | **26.0 MPa** abraded; 17.9 anodised (ISO 4587) | hot-strength curve only | 180° peel 8.0 N/mm, grit-blasted steel | E **1718 MPa**, Tg **62 °C** (ASTM E1640), elongation 3 % | — | Henkel TDS Aug 2019: https://www.gluegunsdirect.com/wp-content/uploads/2023/01/EA-9466-EN.pdf |
| **Araldite 2015-1** | spec **> 15 MPa** at 25 °C (sand-blasted Al, Huntsman A501); typical values only as charts | chart, −60…100 °C | not given | E **1600 MPa**, tensile 31 MPa, elongation 4.2 % | 0.05–0.10 mm "greatest lap shear" | Huntsman TDS July 2018: https://conro.com/downloads/Manuals/Araldite-2015-1-TDS.pdf |

Design allowable, on the lowest home-prep value (DP460, MEK/abrade/MEK, 24.1 MPa). EA 9466's abraded 26.0 is close;
2015-1's guaranteed > 15 MPa is lower, so DP460 or EA 9466 would be picked:

| factor | value | why (`assumed`) |
|---|---|---|
| scatter (typical → minimum) | 0.70 | datasheet values are typical averages. 2015-1's spec minimum is about 0.6–0.7 of typical toughened-epoxy values |
| temperature, 50 °C (car or sun) | 0.60 | EA 9466 Tg 62 °C; DP460 keeps 16–55 % at 82 °C; interpolated |
| home workmanship (the base value is already abrade + solvent) | 0.80 | uncontrolled abrade, contamination, voids, no primer |
| fatigue, 10⁵ cycles (the lock's life basis for the limbs) | 0.30 | toughened epoxy lap joints keep about 25–35 % of static strength at 10⁵–10⁶ cycles |

- **Shear:** 24.1 × 0.70 × 0.60 × 0.80 = **8.1 MPa static at 600 N**; × 0.30 = **2.4 MPa in fatigue at 517 N**.
- **Peel / tension:** **1.0 MPa**, the "small stated value" (about 3 % of the 31–32 MPa bulk tensile strength after the
  same static knockdowns).
- **Compression:** **20 MPa static** (`assumed`: bulk compression about 2× tensile × the static knockdowns).

## 7. Bench test plan (only if Gabriel wants to check the verdict himself)

The FE verdict needs no test. If Gabriel wants to see it, or ever reopens the idea, this is the cheapest plan, all at
home:
1. **Lap-shear coupons of his own preparation** (ASTM D1002 / ISO 4587 shape): 7075 strip 25 × 100 × 1.6 bonded to
   ground O1 or mild steel 25 × 100 × 1.6, overlap 12.5 mm, bond line set with 0.1 mm glass beads or wire shims.
   - Prep: Scotch-Brite or 180-grit abrade, then IPA or acetone wipe. Bond within 30 min; cure 7 days at 20 °C, or
     the datasheet's warm cure.
   - Make 5 coupons. Pull each in a bench vice-and-lever rig with a crane scale (50 kg class). Expect about
     5–8 kN per coupon (24–26 MPa × 312 mm²); a 1.6 mm steel strip yields first, so use 3 mm steel if needed.
   - Pass if the lowest coupon is ≥ 0.7 × the datasheet value and the fracture is cohesive (glue on both faces).
2. **Proof load, 1.5 × the 600 N case on each bonded nut, before fitting:** 1.5 × 1039.6 N = **1560 N** on the catch
   face.
   - Fixture: the nut on a Ø3 h7 pin in a steel block; a Ø3 dowel on the catch face at s 1.345 (the worst position)
     pushed by a lever from a crane scale (lever 5:1 → 312 N at the scale). The string groove is held by a Ø3 rod
     bearing the reaction.
   - Hold 30 s, three times. Pass if there is no visible bond-line crack (×10 loupe, dye penetrant or thin oil wipe),
     and the catch face moves back by less than 0.02 mm (dial indicator).
3. **Inspection:** every 100 shots, the bond line under a ×10 loupe and a trigger-pull spring-scale reading
   (DESIGN_LOCK 3, 15–30 N). Stop at the first crack line or a step in pull force.

The FE predicts the step-2 fixture would crack every one of the three joints (peel 64–191 MPa at 1.0× load).

## 8. Bought steel nut vs a glued nut

| | bought one-piece steel nut (option a, C-open) | glued 7075 + steel piece (best case) |
|---|---|---|
| strength | passes at the riser (734 / 632 vs 1000 / 763.5), subject to the latch re-check and the scallop-fill blend | glue 10–190× over; steel piece 1048–2286 vs 1000 / 763.5 |
| fail-safe | one part, no joint to lose | no: the catch piece or the string head goes free when the bond lets go |
| what is bought | the nut (wire EDM, hardened A2/D2), qty 3 | the steel piece (the same wire-EDM work: blend, R0.1 edge, bore in G3) |
| what Gabriel makes | nothing for the nut | 7075 nut, bonding, coupons, proof fixture, inspection |
| cost | one EDM part per nut; quote pending (Gabriel quotes PCBWay/JLCCNC) | the same EDM part, plus adhesive (about 15–30 € a cartridge, `assumed`) and fixture stock |
| effort | order, inspect | order + about 1 day (machining, prep, bonding, cure, proof) per batch |
| risk | latch re-check of the C-open blend (shared by both) | a structural glue line in peel in a trigger: unintended release |

## Decisions

- **D1. Verdict: not feasible. Option a (bought one-piece steel nut) is unchanged.** Every joint fails both the glue
  check and the steel check, and none is fail-safe. Alternatives:
  - "feasible with a lower margin": rejected. No margin is lowered far enough: even with zero knockdown the shear is
    2× over, and peel is never allowed.
  - more geometries: not run, because the cause is geometric (P1 tension, section 2). Any further design is one of
    the three hand-off types, or the metal-capture family TRIG-NUT already closed.
- **D2. C-open outline for every option**, rather than today's TRIG-FIX outline. This gives the glue its best chance
  and the same latch condition as option a. The TRIG-FIX outline fails the steel riser even in one piece (1104 MPa).
- **D3. Adhesive allowable from DP460's MEK/abrade/MEK value with the stated knockdowns** (2.4 MPa fatigue,
  8.1 MPa static, peel 1.0 MPa). An etched-aluminium base was rejected: Gabriel cannot FPL-etch at home. The verdict
  holds against either.
- **D4. Bond-lost modelled as compression-only, frictionless debonded cells.** Real friction (μ 0.15–0.30 on the
  floor) is about the same as the sear's outboard drag (μ 0.30), so in G1/G2 capture would rest on friction alone.
  That is not a fail-safe, so the verdict on fail-safety rests on geometry: no metal stops the piece outboard
  (G1/G2) or holds the string head (G3).
- **D5. No needs_human.** The steel nut is already chosen, and this study adds nothing to decide.

## Reproduce

```
python docs/trigger_glue/tg_study.py      # 3 joints x (L1 spread x6, L2 nominal, bond lost) -> tg_study.json (~25 min, 4 workers)
```

- `tg_fe.py`: bonded three-body mesh, bond stresses in the interface frame, bond-lost active-set solve.
- `tg_geom.py`: the three joints.
- TRIG-NUT, TRIG-MFG and TRIG-CHK2 files are imported, not edited.
