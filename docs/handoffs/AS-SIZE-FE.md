# AS-SIZE-FE: AS-SIZE's hand sizing checked part by part against 3D FE

Scope: every part AS-SIZE sized (`docs/handoffs/AS-SIZE.md`) except the Tensioner (TENS-ROOT2 has it). Nothing is
redesigned here. Files, all in `docs/as_size_fe/`: `hand_xcheck.py` → `hand_xcheck.json` (loads, hand rows, cam
scaling), `knob_fe.py` → `knob_fe.jsonl` (CableKnob 3D FE, L0–L2), `clamp_fe.py` → `clamp_fe.jsonl` (LimbClamp 3D FE
of the CAD-B STEP, L1–L2), `report.py` → `report.json` (convergence and margins), `common.py`. Method as TENS-ROOT
(gmsh → the repo's TET10 solver, pyamg CG, nodal-averaged von Mises). Labels: FE values `simulated`; loads
`simulated`; models, supports, allowables `assumed` (7075-T6 503, 6061-T6 276, M6 10.9 940 MPa). Nothing `measured`.

## 1. Parts that fail (plain)

1. **CableKnob (6061-T6 as drawn) fails once its M6 is tightened normally.** The ring between the cable groove and
   the 90° countersink is 0.76 mm thick at its thinnest. On a 154 gr shot at E40 the converged FE gives
   **358 MPa there with the screw at 8 kN of preload** (about 10 N·m, a normal M6 10.9 torque): margin **0.77**;
   5 kN: 287 MPa (0.96); 2 kN: 226 MPa (1.22). The countersink alone takes 33 MPa per kN of preload, so 8 kN alone
   already puts 265 MPa there. AS-SIZE's 94 MPa (countersink bearing, margin 2.94 at these loads) missed the
   thin lip and the preload. One dry fire at the cam's limit gives nearly the same (Ts 1700 vs 1830 N).
   **Fix direction:** the same knob in **7075-T6** (8 kN: margin 1.41, cos-law load 1.29) **plus a tightening
   spec of 3–5 kN (about 4–6 N·m)**, which also keeps the M6 screw passing (item 3). The alternative is a thicker lip
   (a counterbored flat head instead of the countersink), which is a bigger change.
2. **Cam H1 boss root and primary post root (R0.2, 7075-T6) yield slightly on a 154 gr shot at E40 at knob setting
   (c):** H1 541 MPa, margin **0.93**; post 512 MPa, **0.98**. At (b): H1 0.99, post 1.02. This is TENS-OPT §9's
   table, confirmed here: the scaling of the R0.2 FE holds (section 3). They pass at E35 (1.06 / 1.12 at (c)),
   at the rear stop (2.11 / 1.39) and, by definition, at the dry fire at the cam's EA limit (1.00).
   **Fix direction:** lower the root stress per kN (a larger root radius where the cable eye allows, or a larger
   boss and post), or accept that the cam holds 154 gr shots only up to limbs of about E 37 GPa at (c).
3. **M6 × 16 countersunk 10.9: conditional.** AS-SIZE's "clamped" row (shear only, margin 3.98) is not valid: the
   joint slips at every reachable preload (friction μP ≥ Ts needs P ≥ 12 kN at μ 0.15). Once it slips, the screw
   carries preload tension plus bending. Hand check, a bolt, so reliable: at 5 kN preload **1.31** (arm 2.5 mm) /
   **1.07** (arm 3.5 mm); at 8 kN **1.09 / 0.92**. It passes with the 3–5 kN tightening of item 1.

### Follow-up list (for a new task; not done here)
- **KNOB-7075:** CableKnob material 6061-T6 → 7075-T6 (no geometry change; CAD material and BOM), and a tightening
  callout for the M6 10.9 countersunk screw: 3–5 kN, about 4–6 N·m (K 0.2 `assumed`), on the CAD-A3 drawing.
  Check: knob lip ≥ 1.5 and M6 ≥ 1.07 at both ends of the band (numbers in section 2).
- **CAM-ROOT-E40:** the H1 boss root and the post root at E40 / setting (c) (0.93 / 0.98): choose between a larger root or
  boss and a stated limb-E ceiling. Gabriel has seen the E35 drop (TENS-OPT §9); the E40 row is the one below 1.
- **Clamp, note for the CAD-B owner (no change needed):** the half-bore's blind end is a sharp internal corner in the
  CAD (347 MPa there, margin 1.45). A tool-corner radius ≥ 0.2 there costs nothing and only helps.

## 2. Table (154 gr shot E40, setting (c); margin = allowable / stress; the dry-fire and rear-stop margins are on the right)

AS-SIZE value = AS-SIZE's own formula or FE coefficient at this task's loads. Ratio = FE / AS-SIZE.

| part (material) | governing section | route | AS-SIZE value, MPa | FE / check value, MPa | ratio | margin before → after | dry fire EA 266 | rear stop | verdict |
|---|---|---|---|---|---|---|---|---|---|
| **CableKnob (6061-T6)**, M6 at 2 / 5 / 8 kN | lip between the groove's upper flank and the countersink (0.76 mm), back side | **3D FE**, L2 converged (+3.2 %) | 94 (countersink bearing; groove 81) | 226 / 287 / 358 (rope-wrap load); cos-law 281 / 321 / 389 | 2.4 / 3.1 / 3.8 | 2.94 → 1.22 / 0.96 / **0.77** | 1.31 / 1.00 / 0.80 | lower (Ts 805) | **fails at a normal tightening**; 1.22 at 2 kN |
| same in 7075-T6 (fix direction) | same | same FE (linear) | – | same stresses | – | → 2.23 / 1.75 / 1.41 | 2.38 / 1.83 / 1.45 | – | holds |
| M6 × 16 countersunk 10.9 | shank at the wing face, preload + bending (the joint slips) | hand: bolt | 136 (shear only, clamped) | 717 at 5 kN (arm 2.5); 881 (arm 3.5); 860 / 1026 at 8 kN | 5.3–7.5 | 3.98 → 1.31 / 1.07 (5 kN); 1.09 / 0.92 (8 kN) | 1.38 / 1.13 (5 kN) | 2.09 / 1.80 (5 kN) | holds at ≤ 5 kN |
| **LimbClamp (7075-T6, wall 3.0, CAD-B)** | half-bore blind-end corner next to the tension wall (sharp CAD corner) | **3D FE** of the STEP, L2 +4.6 % | 140 (clamped-edge plate) | 347 (uniform across the width); 454 (all the exit force on the upper half) | 2.48 | 3.59 → **1.45** (1.11) | 1.56 (1.19) | 3.43 | holds |
| same | tension wall as a plate, at its root on the tab (outer face) | 3D FE, L2 −2.3 % | 140 | 177 (278) | 1.26 | 3.59 → 2.85 (1.81) | 3.07 (1.95) | 7.13 | holds; AS-SIZE's plate model confirmed within 26 % |
| same | tab and wall root at the bore's end | 3D FE, L2 −3.5 % | – | 258 (311) | – | → 1.95 (1.62) | 2.10 (1.74) | 4.31 | holds |
| same | end wall (T3) and its corners | 3D FE, L2 −2.5 % | 7.7 (STR-08 coefficient) | 98 (173) | 12.7 | 65 → 5.1 (2.9) | – | – | holds |
| LimbClamp half-bore (7075-T6) | bearing F/2 on 6.05 × 8, × 2 edge loading | hand: bearing (cross-check: FE tab root above) | 95 | 95 | 1.0 | 5.30 | 5.72 | 13.8 | confirmed |
| 6 × 25 axle pin, ISO 8734 dowel / CAD alloy steel | mid-span bending, span 17.2 | hand: beam | 352 | 352 (clevis-pin formula identical; edge-loaded pin 135) | 1.0 | 3.69 / 1.76 | 3.98 / 1.90 | 9.64 / 4.60 | confirmed |
| Bore sleeve 6/10 × 8.4, CuSn8 | pin bearing | hand: bearing | 58 | 58 | 1.0 | 3.45 | 3.72 | 9.00 | confirmed |
| Cam bore Ø10 (7075-T6) | sleeve bearing / shear-out (wall 4.5) / 1.0 wall behind the R7.5 hub groove | hand (upper bound on the 1.0 wall) | 35 / 30 / 109 | same | 1.0 | 14.4 / 9.55 / 4.62 | 15.6 / 10.3 / 4.98 | ≥ 12 | confirmed (a notch factor 2 on the 1.0 wall still leaves 2.3) |
| **Cam primary post root R0.2** | root fillet | FE (CAD-A, converged), scaling checked | 512 | 512 | 1.0 | **0.98** | 1.06 | 1.39 | fails by 2 % at E40 / (c) |
| **Cam H1 boss root R0.2** | root fillet | same | 541 | 541 | 1.0 | **0.93** | 1.00 | 2.11 | fails by 7 % at E40 / (c) |
| Cam lug and pillar / H1 lobe / primary groove / H1 groove | – | same | 380 / 404 / 234 / 175 | same | 1.0 | 1.32 / 1.25 / 2.15 / 2.88 | 1.43 / 1.34 / 2.32 / 3.10 | ≥ 1.87 | holds |
| Cable / primary string (assumed cord) | tension at the eye, N | – (a rope) | 1830 / 849 N | same | 1.0 | 3.93 / 7.07 | 4.24 / 7.62 | 8.9 / 10.0 | holds (`assumed` cord strength) |

Loads (`simulated`, BAL-03 lumped model via TENS-OPT `dryfire_r02.json`, setting (c) B(−196.95, 39.99), the worst on the
slot; E40 = E35 × 40/35 `assumed`):

| case | Tp, N | Ts, N | axle, N | clamp (both limbs), N |
|---|---|---|---|---|
| 154 gr shot E40 | 848.5 | 1829.8 | 2297.9 | 1985.0 |
| rear stop E40 | ≤ 600 (the string-force hard limit, upper bound) | 805 (TENS-ROOT) | 879.8 | 879.8 (2 × 367 N axial per limb, STR-08, along the full-draw tip direction) |
| one dry fire at the cam's limit, EA 266 kN (E35, TENS-OPT §9) | 787.0 | 1699.6 | 2129.6 | 1841.6 |

## 3. Classification (why FE or hand)

| part | simple section? | reason |
|---|---|---|
| CableKnob | **no → FE** | a 0.76 mm curved lip between a 45° cone and a groove, loaded by the cord on one side and the head on the other, plus the screw's wedge |
| LimbClamp | **no → FE** | a 3.0 plate held on three edges by a tab, an end wall and a bolted spacer, with a blind half-bore and two M3 tapped holes 1 mm from the slot |
| M6 screw, axle pin | yes → hand | a bolt and a pin in bending and shear |
| sleeve, cam bore, clamp half-bore | yes → hand | bearing of close-fit pins; shear-out on two planes |
| cam roots | already FE | AS-SIZE / CAD-A R0.2 FE: post 602.3 / 598.7 / 603.1 MPa per kN over three meshes, H1 298.8 / 296.0 (< 1 %). The model is linear, and its load direction is the lead to a fixed point in the cam frame, which is set by the cam's own groove, not by the knob (`docs/as_size/cam_h1_fe.py`). Moving the knob to (b)/(c) changes only the tension, so TENS-OPT's scaling holds. No new run |

## 4. Convergence and memory (`report.json`)

| series | peak, MPa per kN: L0 / L1 / L2 | last halving | peak memory GB |
|---|---|---|---|
| knob lip, rope-wrap load | 97.1 / 111.7 / 115.3 | +3.2 % ✔ | 1.76 / 1.73 / 2.18 |
| knob lip, cos-law load | 122.4 / 140.9 / 145.9 | +3.5 % ✔ | same runs |
| knob lip, preload | 33.0 / 33.2 / 33.1 | −0.2 % ✔ | same runs |
| clamp plate root (brace / upper half / full draw) | – / 91.2 / 89.1; 141.8 / 140.2; 80.3 / 80.1 | −2.3 / −1.1 / −0.2 % ✔ | 2.37 / **4.42** |
| clamp blind-end corner (brace / upper half / full draw) | – / 167.3 / 175.0; 218.1 / 228.6; 156.6 / 166.4 | +4.6 / +4.8 / +6.3 % (sharp CAD corner; near-converged where it governs) | same runs |
| clamp tab root | – / 134.8 / 130.0 | −3.5 % ✔ | same runs |

Knob levels: L0 full knob, 0.2 mm over the lip; L1 half model (symmetry plane through the load), 0.1 mm in the loaded
sector; L2 the same plus a 0.05 mm ball at the lip peak, knob frame (−6.32, 0, 2.99): the groove's upper flank at
the back, s1 +67 MPa per kN (tension). Clamp levels: 0.4 mm on the walls; L1 balls of 0.2 mm, L2 of 0.1 mm at the peaks.

**Memory: the clamp L2 run peaked at 4.42 GB, above the task's "about 3 GB".** It ran to the end and its result is
used, but it breaks that acceptance line; with the 8-run budget spent it was not redone smaller. The other seven runs
stayed at or below 2.4 GB. Eight runs in total: knob L0 twice (the first with a mis-scaled preload, discarded), L1,
L2; clamp L0, L0b (both with rejected pin supports, kept in `scratch/`, not committed), L1, L2.

**Points kept out of the margins (model artefacts, all growing with refinement):**
- clamp, fused-spacer corner at the slot face (z 15.2): 91.5 → 138.2 (+51 %). The real spacer is a separate part
  clamped by two M4; the wall's bending there is the plate value (≤ 89 per kN on the outer face);
- clamp, the rigid pin's end edge in the half-bore (z −9.1): 357 → 400 (+12 %), compressive (s1 −171). Bearing is
  covered by the hand check (95 MPa with × 2 edge loading);
- knob, the countersink's lower edge where the rigid head's contact ends (r 3.2, z 0.9): 65 → 86 per kN under the
  cable (+16–21 %), 60 → 64 under preload (+6 %). It is a contact edge on a convex corner: local bedding-in of the
  countersink, not the lip;
- clamp L0 with springs over the whole half-bore (bilateral): fictitious tension at the split face and the blind
  end (237–365 per kN), rejected; L0b's z-fixed patch at the bore mouth gave a fixity-edge peak (250), rejected.

**Sensitivities (each input once over its range):**
- knob: the cord pressure law (uniform in angle, as a rope wrap, vs cos law) +26 %, kept as the band; screw preload
  0–8 kN: the dominant input (×1.6 from 1 to 8 kN). Below 1 kN of preload the head contact opens over 44–52 % of the
  cone and the bilateral model is not valid, so only P ≥ 1 kN is reported. The head radius variant (r 5.65)
  was not run.
- clamp: the exit force over the width (uniform / all on the upper half / all on the lower half): plate +57 % / −49 %,
  corner +31 % / −28 %, kept as the band; the load direction (brace vs full draw): −10 % at the plate. The fused-spacer
  assumption was not varied.

## Decisions

1. **Loads at knob setting (c), not (b).** Gabriel chose (b) and the slot runs from (b) to (c). Every load is largest
   at (c) or within 1 % of it. The alternative, (b), would hide the end of the dial. The verdicts are the same at (b),
   except the H1 root, which goes from 0.93 to 0.99.
2. **CableKnob judged with the screw preload as an input.** AS-SIZE had no preload in the knob, and its M6 row needs
   one. A preload range of 1–8 kN replaces the single value. The alternative, one assumed torque, would hide the
   finding that the 6061 knob's margin depends on it.
3. **M6 hand check corrected, not FE'd.** The screw is a bolt: a simple section. The correction is in the load case
   (the joint slips, so the screw carries preload tension plus bending), not in the method.
4. **Clamp pin as a rigid pin on its loaded arc and length only.** The alternatives were bilateral springs on the
   whole half-bore (rejected, fictitious tension) and a flexible pin (needs contact, not in the solver). The bore's
   bearing is judged by the hand check, which covers pin bending by its × 2 edge factor.
5. **No new cam FE.** The R0.2 FE is converged and linear, and its load direction does not depend on the knob. One run on
   the cam (about 25 min, 385 k tets) would only have repeated it.
6. **Nothing redesigned, no rule or threshold changed.** The fixes in section 1 go to follow-up tasks.
