# TRIG-CHK2 handoff: nut closing on the real midarm eye, insert peel, thin sections

## Pass 3 (2026-12-03): metal-only retention (R9c retired, DESIGN_LOCK §3)

Verification on TRIG-FIX's layout (`docs/trigger_fix/trigfix_spec.json`) with the **glue counted as zero**: the nut insert and the trigger block touch their 7075 only through unilateral contacts (no tension, no penetration). The insert is free to settle in its pocket clearances. Checked over the whole nut–sear contact travel (14 dowel positions, s −0.015…1.345), friction ±μ, at 517 and 600 N, μ 0.05/0.15/0.30.

Loads are `simulated` (TRIG-FIX run maxima N_ns 1039.6 / 895.8 N, N_st 380.4 / 327.6 N; D12 tolerance-corner maxima 1048.5 / 903.4 N for the spreads). Stresses are `assumed` (2D plane strain FE, rigid node-to-node contact, LCP). Nothing measured. Scripts and tables: `docs/trigger_chk2/chk2v3_*`.

**Verdict:**
- **Closing (R12):** PASS, unchanged from pass 2, kept.
- **Peel:** replaced. No bond line is structural any more.
- **Metal-only checks:** PASS, after one clearance/cutter correction to the inboard stop (Decision P3-3). As drawn, the inboard stop FAILS.
- **Thin sections:** pass 2's table holds, plus two dry rows.

No rule, threshold or test was edited.

| check (600 N, μ 0.30 unless noted) | dry result | limit | verdict |
|---|---|---|---|
| Nut shoulder (R9b-type average bearing on the worst flat 0.24, W 6.55) | R = μN exactly (311.8 N; 300 N/kN). **198.4 MPa** (D12 corner N 200.1). Spread over 324 TRIG-03 stacks × W 6.55/6.60: **143.2–200.1 MPa**. 517 N: 170.9 / 172.4 | 250 | **PASS** (margin 20 %) |
| Nut inboard stop **as drawn** (pocket end R0.5 by Ø1: cannot enter the 0.85 slot; read as the Ø0.8 that can) | 311.8 N on a 0.09 straight wall: **529 MPa** average | 250 | **FAIL** |
| Nut inboard stop **with Decision P3-3** (heel riser is the stop, inboard end kept clear) | 311.8 N on the riser flat 0.25: **190.4 MPa** (corner N 192.1). 517 N: 164.1 / 165.5 | 250 | **PASS** (margin 23 %) |
| Nut hook (heel lift, glue zero) | lift **≤ 225.9 N** (worst gap set, s 1.345, +drag; R0.3-end variant 237.8). Average on the drawn hook face 0.58: **59.5 MPa** (corner N 60.0). 517 N: 210.7 N, 55.5 MPa | 250 | **PASS** |
| Hook strength (TRIG-FIX hand calc rescaled from 454 N to 225.9 N) | root shear 36.3 MPa, cantilever bound 114.7 MPa | Sy 503 / shear 331 | PASS |
| Insert tip with the glue at zero (dry ÷ worst bonded, same mesh, levels 1/2/3) | ratio 0.988 / 1.003 / **1.006** → fatigue **755.3 MPa** at 517 N (TRIG-FIX 750.8), static 876.3 at 600 N | 763.5 / 1000 | **PASS** (margin 1.1 % / 12 %) |
| Insert root, glue at zero, whole travel | dry root peak always at s ≤ 0.6 (levels 1–3), so TRIG-03's bond-lost FE (s ≤ 0.6) covers the whole travel: 687.4 MPa | 763.5 | PASS (unchanged) |
| Trigger block floor (dry, no lips) | peak **139.3 MPa** (corner N_st 141.1), converged (137.9 at level 1). Seated contact ≥ 0.82 mm long; 517 N: 119.9 | 250 | **PASS** (margin 44 %) |
| Trigger block lips | **0 N needed**. The roller line of action crosses the floor at u 1.57–2.16 inside the backed span 0.91–3.68, and the dry FE finds a seated equilibrium at every roller position. TRIG-FIX's bound (180 MPa on the full 380 N) stays as the backstop | Sy 503 | **PASS** |
| Trigger block pocket end wall | ≤ **57.5 N** along the back (0.146 N_st at the release tangent), 7.1 MPa averaged over the 1.62 mm end face | 250 | PASS |

### P3.1 Model (`chk2v3_metal_nut.py`, `chk2v3_metal_block.py`)
- **Nut:** pass 2's whole-nut model (pin arc, balancing string force). The bond layers are voids, 0.02 mm thick. Six contact lines: deep floor, tip floor, hook face, inboard wall, shoulder, heel riser.
  - Clearances enter as gaps (24 sets): tip floor low 0 / 0.01 / 0.02, deep floor low 0.01, hook 0 / +0.02, and the inboard stop as wall only, riser only, or both line-to-line.
  - The pocket-end corner profile (R_END 0.4 or 0.3) enters as per-pair setbacks.
- **Contact:** rigid, frictionless, solved as an LCP on the condensed flexibility C K⁻¹ Cᵀ (NNLS).
  - Weak regularisation springs (1e-3 N/mm per pair) hold the floating insert.
  - Force balance on the insert closes to ≤ 1.4e-4 N per N of load. LCP penetration ≤ 0.008 µm.
- **Mesh:** levels 1 and 2 (37.6k / 94.4k nodes). Every resultant agrees within 1 % (hook 224.2 → 225.9 N; shoulder and inboard 311.8 N at both levels).
- **Frictionless is the upper bound on the walls.** The insert's s-equilibrium gives wall load = μN − floor friction. The "both stops line-to-line" set shows no squeeze: the shoulder stays at μN.
  - Coulomb friction trials (steel on dry 7075, μ_f 0.3/0.6) lower the walls by ≤ 4 % and the hook by 5–16 %, but they do not converge to 1e-3. They are reported in the JSON as indicative only.
- **Bearing is judged as TRIG-03/TRIG-FIX judged R9b:** resultant / (W × drawn flat).
  - The FE also gives the pressure on the touching length. Wherever the insert tilts by microradians, rigid flat-on-flat contact concentrates on an edge: hook at the inboard end of the step face, riser at its lower edge, inboard wall at a flat end. There the mean over the FE contact is 0.6–3.5 GPa and grows with mesh refinement (singular).
  - These peaks are reported in `chk2v3_metal_nut.json` (`mean_on_contact_MPa`, `p_node_peak_MPa`) and not judged. On the part, the 7075 beds in locally at the first full-load cycle, over a few µm, which does not change the latch geometry.
- **Tip floor** (not one of §3's listed checks; known above 250 since TRIG-03): mean over the touching length ≤ 399 MPa at 600 N, with the dowel on the 0.15 mm overhang at s 1.345. That is compressive and under Sy 503. Averaged over the 2.05 mm floor it is 90 MPa.
- **Insert tip:** dry against the epoxy-bonded reference used by TRIG-03's governing combo (E_a 2 GPa, t 0.08; also 3 GPa / 0.02 and tied). The maximum is on the catch face at s 1.089, load at s 1.345. Output: `chk2v3_metal_nut_tip.json`.
- **Block:** pass 2's whole-trigger model, with the back bond a void. The floor and the lower end wall are contacts. Levels 1/2: 43.9k / 112.5k nodes.

### P3.2 Thin sections, dry additions (`chk2v3_metal_nut_sections.json`, level 2, 600 N μ 0.30)

| part / location (frame B) | least section | loaded by | stress (dry) | limit | why |
|---|---|---|---|---|---|
| Nut: bore ligament, notch to bore (pass 2 box) | 1.70 | whole sear-to-pin path | max tension **362.6 MPa**, von Mises 315.3 (pass 2 bonded: 318 / 281) | Sy 503: SF 1.39 | as pass 2 |
| Nut: pocket end to bore, B(−188.6…−186.6, 13.4…15.2) | **1.92** (Ø0.8 end, inboard end 0.04–0.06 clear; R11 1.5) | inboard drag via the hook end face (riser stop), heel lift | von Mises ≤ 406.5 MPa, p95 315.6. Max tension 561 MPa at 0.20 mm from the mesh's **square** pocket corner (R0.4 on the part); singular inside 0.2 mm | Sy 503: SF 1.24 on von Mises | 0.85 slot under the hook vs bore z 16.0 |
| Nut: hook over the heel, B(−189.3…−188.0, 13.4…14.6) | 0.95 hook over the 0.40 step | heel lift ≤ 226 N, riser 312 N | von Mises ≤ 406.5, p95 317.4 | Sy 503 | heel step 0.40 |
| Trigger: 7075 behind the block (dry) | as pass 2 | N_st into the floor | von Mises p95 242.7 (level 2). Peak at the singular end-wall corner contact | Sy 503 | as pass 2 |

### P3.3 Reproduce
```
python docs/trigger_chk2/chk2v3_metal_nut.py 1 2        # ~45 min, 2 workers -> chk2v3_metal_nut.json
python docs/trigger_chk2/chk2v3_metal_nut.py tip 2 3    # ~40 min -> chk2v3_metal_nut_tip.json (level 1 also run: ratio 0.988)
python docs/trigger_chk2/chk2v3_metal_nut.py sections 2 # ~5 min  -> chk2v3_metal_nut_sections.json
python docs/trigger_chk2/chk2v3_metal_block.py 1 2      # ~10 min -> chk2v3_metal_block.json
```
Note: `drawn_flat("riser")` in the script is 0.26 (root R0.12). The table above uses 0.25 (root R0.13 at its upper tolerance), recomputed from the same FE resultant (311.8 N): 190.4 instead of 183.1 MPa.

## Decisions

- **P3-1. Glue zero = rigid frictionless unilateral contact on every former bond line, with gap sets for settling.**
  - Alternative: Coulomb friction (lower wall loads, not converged robustly) or bonded-with-cracks (relies on glue, against §3).
  - Frictionless bounds the shoulder, inboard and riser loads from above by equilibrium.
- **P3-2. Bearing judged as average bearing on the drawn flat**, as R9b and TRIG-FIX's hook and inboard calcs were. Rigid-contact edge peaks are reported, not judged.
  - Alternative: judge the mean on the FE contact length. Rejected: it does not converge (edge singularity under microradian tilt), so it cannot be compared with a 250 MPa average-bearing allowable.
  - Recommended bench check: inspect the hook face, riser and shoulder for brinelling after the first 20 full-draw cycles.
- **P3-3. Inboard stop = the heel riser against the hook end face; the pocket's inboard end kept clear.** This is the fix for the one failed metal check.
  - TRIG-FIX's pocket end (R0.5 corners, Ø1 side mill) cannot be made: the slot under the hook is 0.85 high (0.87 with clearances), so a Ø1 cutter cannot enter it, and R0.5 corners overlap. **The slot and its end are cut with a Ø0.8 side mill (corners R0.4), long-reach, from both faces (reach ≥ 3.4 mm).** With R0.4 the inboard end has only a 0.05–0.09 straight wall: 529 MPa, fails.
  - CAD-D dimensions (frame B as TRIG-FIX §5.1–5.2):
    - riser clearance **0.00–0.02** (hook end face at the insert riser line (−189.1710, 13.8187)→(−189.1535, 13.4190), offset 0.00…0.02 inboard);
    - pocket inboard end **0.04–0.06 inboard of the longest insert's inboard end**, so it never touches;
    - hook end face lower corner **chamfer 0.10 × 45°** (clears the insert's R0.12–0.13 step root);
    - riser bearing flat 0.25 (z 0.02…0.27 below the catch face) → 190.4 MPa.
  - The pocket-end-to-bore ligament becomes 1.92–1.94 mm (R11 ≥ 1.5 kept).
  - Alternatives:
    - (a) Inboard end cut with Ø0.6 (R0.3): straight wall 0.29 ≥ the insert's 0.25 flat, also 190.4 MPa. It needs a Ø0.6 long-reach cutter and leaves the riser to be kept clear instead. Equal on the numbers, but it adds a smaller tool.
    - (b) Both line-to-line: the stiffer inboard end takes it all (529 MPa as drawn).
  - Neither the insert, the catch face, the tip, the shoulder nor the hook face moves, so every latch result (TRIG-FIX §3/§6, TRIG-CHK1 rules) stands. Nothing to rerun beyond this pass's own checks, which were run with this layout (`R_END 0.40`, `riser` stop rows).
- **P3-4. Insert tip re-judged by ratio, not absolutely.** My 2D mesh cannot resolve the R0.12 root like TRIG-03's 0.001 mm FE. The dry ÷ bonded ratio at TRIG-03's governing location (1.006 at level 3) is applied to TRIG-FIX's number.
  - The ratio rises with refinement (0.988 → 1.003 → 1.006). At the observed increments a 4th level would add about +0.002, leaving the fatigue margin ≥ 0.8 %.
- **P3-5. Peel acceptance under the new lock line.** With R9c retired and the glue counted as zero, no bond line carries load, so there is no peel stress left to bound. Pass 2's peel numbers (295–312 MPa nut heel, 121 MPa block) stand as the reason the glue cannot be structural. They are not a design check any more.

---


## Pass 2 (2026-12-03): verification of TRIG-FIX's layout

Verification only, on `docs/trigger_fix/trigfix_spec.json` (TRIG-FIX, merged; `docs/handoffs/TRIG-FIX.md`). No rule, threshold, test or part was changed. Loads `simulated` (2D latch twin, true runs; N_ns / N_st = TRIG-FIX run maxima 1039.6 / 380.4 N at 600 N, 895.8 / 327.6 N at 517 N); stresses `assumed` (2D plane-strain FE, hand calcs); adhesive constants `assumed` (E_a 2–3 GPa, ν 0.38, t 0.02–0.08). Nothing measured. Scripts and tables: `docs/trigger_chk2/`.

**Verdict: closing PASSES; peel FAILS on both bonded latch inserts (needs Gabriel); thin sections listed, none over its material limit.**

| check | result | governing number (600 N, μ 0.30 unless noted) |
|---|---|---|
| R12 closing, real midarm eye (CAD R4.0 and TRIG-22 R4.75) | **PASS** | captured at μ 0.05 / 0.15 / 0.30, 517 and 600 N; interference 0; push 32.93° (≥ 12°, margin 20.9°); nut −4.58° at the rear stop; least nut–midarm gap 0.30 mm over every pose |
| Peel, nut catch insert with the 7075 heel hook | **FAIL** | deep-floor bond in tension in every phase: **295–312 MPa** (converged, away from the bond ends) over 2.26 mm; the hook gap **opens** 42 µm, so the hook never takes the lift while the bond is intact |
| Peel, trigger release block with the 0.8 mm lips | **FAIL** | back bond in tension at the block's lower end: **63–403 MPa** (nominal 121) over ≤ 0.69 mm, in every roller position |
| Peel, sear tail roller | not bonded | captive on its pressed axle (TRIG-FIX 5.3) |
| R9c as TRIG-FIX counts it | **depends on a bond line in tension** | the 0.70 mm hook-face line opens; floors alone give 10.42 MPa > 10 (TRIG-FIX's own number) |
| Thin sections < 2.0 mm (nut 7075-T6, sear 4140, trigger 7075-T6) | listed, none over Sy | least margin: nut bore ligament 1.70 mm, 318 MPa tension at the bore edge (Sy 503, SF 1.58) |

### P2.1 Nut closing (R12)

Script `docs/trigger_chk2/chk2v2_closing.py`, table `docs/trigger_chk2/chk2v2_closing.json`. It calls `latch_contact` directly (not TRIG-CHK1's `run_case`, which TRIG-FIX used) through TRIG-CHK2's midarm wrapper (`docs/trigger_v3/trigchk2_closing.py`: CAD PlateMidarmV2 y-slab section in the nut band, turned with the real linkage). μ_st = 0.005.

| variant | 517 N μ 0.05 / 0.15 / 0.30 | 600 N μ 0.05 / 0.15 / 0.30 | interference | min push | nut at rear stop |
|---|---|---|---|---|---|
| CAD eye R4.0 | captured, released ×3 | captured, released ×3 | 0 | 32.93° | −4.58° |
| TRIG-22 eye R4.75 | captured, released ×3 | captured, released ×3 | 0 | 32.93° | −4.58° |
| twin rear bushing (reference) | captured ×3 | captured ×3 | 0 | 32.93° | −4.58° |

- Geometric check, independent of the sim: the TRIG-FIX nut against the midarm outline over every pose of the closing grid (rear pin x −183.52…−175.02, nut −6…+46°). The least gap is **0.300 mm (R4.0) / 0.2995 mm (R4.75)**, equal to the relief clearance: nothing touches.
- R12 margin: 32.93 − 12 = 20.9°. Push and rear-stop angle are the same as TRIG-03 with the R3.0 bushing, so the relief removed the blockage that pass 1 found (+1.34°).

### P2.2 Peel of the bonded inserts

**Model.** Pass 1's 2D continuum (Q4 graded grid, epoxy layers as continuum, steel insert, 7075 on the real outline). Three changes:
- TRIG-FIX geometry: heel step 0.40 × 1.00, hook face over it with its own epoxy line t_h (0.005 / 0.02) or as an open gap, riser clearance 0.02, both inboard insert corners chamfered 0.3, pocket corners R0.5. Material map checked by plot.
- **Whole nut** (`chk2v2_peel_fullnut.py`), not a clamped cut. The Ø3 bore is held by the pin on the ±60° arc where it bears. The string pulls horizontally (+x) on the CAD groove front wall at B(−181.36, 25.08), sized per load case to zero the moment about the pivot. Check: string / N_ns comes out at 0.61–0.90, against the twin's 600 / 1012 = 0.59 at latch.
- The clamped-cut model (`chk2v2_peel_nut.py`, pass 1's BC) gives the same picture: hook gap opens 3–21 µm, deep floor 148–232 MPa at level 1.

Loads: dowel at s −0.015 … 1.345 (latched, creep both ways, release slide, pull-away), friction ±μ, N_ns run maxima per (F, μ), W 6.55.

**Nut catch insert** (sweep: t 0.02/0.05/0.08, fit 0/0.02, E_a 2/3, walls bonded/free, hook bonded t_h 0.005/0.02 or gap; mesh level 2):

| line | 600 N μ 0.30 | 517 N μ 0.30 | 600 N μ 0.05 |
|---|---|---|---|
| deep floor (heel), mid-layer peak incl. end cell | 167–452 MPa | 144–389 | 143–376 |
| deep floor, converged away from the ends (nominal t 0.05, E_a 3, walls free, hook gap), levels 1/2/3 | **312 / 309 / 295 MPa** | 269 / 266 / 254 | — |
| deep floor, length in tension / tension resultant (nominal) | 2.26 mm / 1.32 kN | 2.26 mm / 1.14 kN | — |
| hook gap change (hook as gap) | **opens 5–162 µm** (nominal 42 µm, converged 37.6 / 41.7 / 42.2) | opens 4–139 µm | opens 5–142 µm |
| hook face if bonded | 658–1579 MPa tension | — | — |
| inboard wall if bonded | 166–1683 MPa tension | — | — |
| tip floor compression (away from ends) | 258–506 MPa (epoxy allowable 70–100, `assumed`) | — | — |

- **Why the hook does not help.** Under N_ns the 7075 lip under the insert bends away from the body (pass 1's doubler effect). The pocket opens across its height: the floor moves away from the insert heel, and the hook (part of the stiff body above) moves away from it too. The bond under the heel is pulled apart by the 7075, not by the insert lifting, so a stop over the heel never touches. The hook only carries load after the heel bond has cracked and the insert starts to tip (TRIG-03's bond-lost case). There it is a backup, not what keeps the bond in compression and shear.
- So DESIGN_LOCK §3's "the bond carries only shear and compression" is not true for this layout. Every bond line on the heel goes into tension at the first full-load cycle, at several times any epoxy's tensile strength (30–50 MPa, `assumed`).
- **R9c consequence.** TRIG-FIX's 9.04 MPa counts the 0.70 mm hook-face bond line. That line opens (or peels at 658–1579 MPa if bonded). The floors alone give 10.42 MPa (> 10, TRIG-FIX's own number). With the heel's 2.26 mm of tension zone also lost, the bond-alone path is far shorter still. R9c is not met on any bond line that stays intact.
- Converged: away-from-end peel 312 / 309 / 295 MPa over 35.8k / 90.3k / 211k nodes. The cell at the bond end is singular (bi-material corner) and is not used.

**Trigger release block** (`chk2v2_peel_block.py`, table `chk2v2_peel_block.json`):
- Model: the exact O1 block polygon and the generated 7075 trigger, whole trigger meshed, pin on its bearing arc, finger at the groove balancing the moment. Roller normal to the R6 face at 7 points from the latch contact to the release tangent, N_st / 5.0 mm (roller width), friction ±0.005.

| | 600 N (N_st 380.4) | 517 N |
|---|---|---|
| back-bond peel, away from ends | 63–403 MPa (t 0.08 … 0.02); nominal t 0.05 / E_a 3: **121 MPa** | 54–347 MPa; nominal 104 MPa |
| length in tension | ≤ 0.69 mm (lower end, u 3.1–3.7 of 3.74) | |
| compression | ≤ 72 MPa (allowable 70–100) | |
| convergence (nominal, levels 1/2/3) | 115 / 121 / 148 MPa away from the end (still rising: the end corner governs); length in tension 0.603 / 0.608 / 0.611 mm (converged) | |

- The tension is at the block's lower end in every roller position. It grows from about 54 to 119 MPa (600 N, nominal) as the contact rolls up the face toward release.
- **Geometry finding:** the generated trigger has **no 7075 behind the top 0.92 mm of the block back**. The roller/sear clearance cut takes the outline onto the back plane at B(−196.70, 0.56). Behind the next 1.2 mm the backing is a wedge 0.15–1.46 mm thick. Restoring a 1.5 or 2.5 mm backing there does not change the peel (53.5–117.5 MPa at level 2, same model; a one-off check, not committed): the tension is not caused by the missing backing.
- Leaving the lower end unbonded (relief beyond u 3.0 or 2.6) moves the tension up the back (up to 77–96 MPa at the new end) and raises compression to 87–120 MPa. Partial unbonding does not fix it.
- **Lips:** two 0.8 mm 7075 lips over 0.75 mm steps are about 15× softer (per mm of length) than the 7 mm-wide back bond (hand estimate: cantilever 3EI/L³ ≈ 2 × 21.8 kN/mm/mm vs M/t ≈ 670 kN/mm/mm). They take about 6 % of the lift while the bond is intact. Like the nut hook, they catch the block only after the bond end has cracked.

**Other bonded joints** (not latch inserts, listed for completeness):
- Tail roller: captive, no bond.
- Pivot pins bonded in place with retaining compound (TRIG-FIX §4). Under the radial pivot load a fully bonded thin film carries σ ≈ ±2F/(π d L): about ±39 MPa (nut, F ≈ 1.2 kN, L 6.6), ±29 MPa (sear, 1430 N over 10.5) and ±12 MPa (trigger). The far side is in tension. In an H6/h5 + H7 joint the radial load is carried by metal contact and the compound only fixes position, so a crack on the unloaded side does not change the load path. It does put the compound in tension (§E wording). Flagged with the decision below, not judged.

### P2.3 Thin sections (< 2.0 mm), TRIG-FIX layout

Method:
- `chk2v2_thin.py`: local thickness (largest inscribed disc) on a 0.02 mm raster of the real bodies. The nut is its outline minus the insert, bond lines, hook gap and Ø3.05 bore. The sear is the centre plate and cheeks with their holes. The trigger is the generated outline minus the block and the bore.
- Convex corners always read thin by this measure; each region was looked at and is named below.
- Stresses: `chk2v2_sections_fe.py` (the two whole-part FE models, 600 N μ 0.30), or a hand calc where stated.

| part / location (frame B) | least section | loaded by | stress (600 N) | limit / status | why it is that thin |
|---|---|---|---|---|---|
| Nut: bore ligament, notch to bore, B(−189.3…−187.3, 14.8…17.2) | **1.70** (TRIG-FIX 1.704) | the whole sear-to-pin load path | FE: **318 MPa tension at the bore edge** B(−187.8, 15.73), von Mises 281 (cells within 0.3 of the pin arc excluded); +50 % → 477 | Sy 503: SF 1.58; R11 1.5 met | notch for the sear nose vs the bore z 16.0 (TRIG-14/23) |
| Nut: 7075 under the insert tip, outboard of s 0.94 to the R8 periphery | 1.0 → 0.08 (runs out at R8) | tip floor bearing | FE: 95th percentile von Mises 233 MPa. Peak 483 MPa / 636 MPa tension is in the model's square root-notch corner (s −0.85), radiused on the part | Sy 503; R5 backing < 1.0 here (known since TRIG-03); tip-floor bond compression 258–506 > 70–100 | R8 periphery crosses the step |
| Nut: hook tip at the riser, B(−189.16…−188.5, 13.45…14.49) | 0.8 at the riser (corner reads 0.12) | the heel lift, but only once the heel bond has failed (P2.2) | TRIG-FIX hand calc on 454 N: bearing 69.4, root shear 73.0, cantilever bound 230.5 MPa | Sy 503 | the riser of the insert step |
| Nut: front horn of the string hook, z 24–26.6 | 2.27 wide in x at the root z 24.05, on two 1.8 cheeks | string bearing | pass 1: 171 MPa bending, 211 von Mises (section unchanged: the horn trim only removes material above z 26.64) | Sy 503: SF 2.4 | CAD NutV2 groove + 3 mm slot |
| Nut: closing relief zone A ligament, B(−190.2…−187.8, 8.3…10.0) | 2.76 to the pocket floor (corners R0.3 read 0.2–0.36) | lip bending | FE: von Mises ≤ 186 MPa, compression ≤ 198 | Sy 503 | relief corners only |
| Nut: edge slivers B(−189.88, 17.79 / 19.79) | 0.28 / 0.8 (corners) | none | — | engrave + file | outline facets |
| Sear centre plate (4140): roller lug ring about the Ø2 axle, B(−203.45…−199.37, −0.48…2.98) | **1.0** radial in x-z; fork walls **0.9** thick in y | axle load N_st 380 N, 190 N per wall, toward −x / +z | bearing 105.7 MPa (TRIG-FIX); net section 190 / (2 × 1.0 × 0.9) = 106 MPa, ×Kt 3 ≈ 317; +50 % → 159 / 476 | Sy 655: SF 2.1 at Kt 3 (net 6.2) | lug R2.0 about the axle inside the roller (Ø6) and the 5.2 fork slot |
| Sear centre plate: pivot boss wall | 1.55 (corner at the keep-out arc reads 1.0) | pivot reaction ≤ 1430 N | pass 1: lug net 45, ×Kt 3 134 MPa | SF ≥ 4.9 | boss R3.05 against the keep-out arc R9.4 |
| Sear cheeks: lock-pin wall / boss wall / nose-dowel wall | 1.55 / 1.55 / 1.80 | lock pin 812 N / pivot / N_ns 1040 N | pass 1: 77 bearing, 37 tear-out / 45 / 94 bearing, 165 bending (+3 % for 1040 N: 97 / 170) | 4140 Sy 655 / R9b 250 | cheek layout (unchanged) |
| Trigger 7075: backing wedge behind the block back, B(−197.3…−195.8, −1.5…0.6) | **0 → 2.0** (none behind the top 0.92 of the back) | N_st into the pocket floor | FE: von Mises ≤ 219 MPa (95th percentile 149), compression ≤ 247 | Sy 503: SF 2.3; R9b-type bearing ≤ 250 met | roller / sear clearance cut |
| Trigger 7075: lips over the block steps (out of plane) | **0.8** | block lift, only once the back bond has cracked | TRIG-FIX bound on the full N_st 380 N: 180 MPa; FE lift resultant at 600 N: ≈ 32 N per mm of width, ≈ 160 N over the 5 mm roller width | Sy 503 | 0.95 step under a flush lip |
| Trigger 7075: sliver at the block's lower end B(−199.3, −1.9) | 0.04–0.18 | none | — | **machinability: will break off** (pass 1) | face-plane clearance |
| Trigger 7075: pad corner B(−194.5, −2.5) | 0.16 (corner) | block reaction spreading | FE von Mises ≤ 41 MPa | fine | pad cut line |
| Trigger 7075: sear / roller clearance corners B(−204.1, 6.8), (−206.8, 7.7); rear tab spot face B(−226.2, 8.1) | 0.2–0.32 (corners) | none (CAD-09: spring seat only) | — | — | clearance cuts, CAD spot face |

No section is above its material limit. The two that matter for the design are the nut bore ligament (SF 1.58, the least margin in the latch, `assumed` stresses) and the missing backing behind the top of the trigger block back.

### P2.4 Fixes for the peel failure (for Gabriel; 600 N, μ 0.30)

- **(a) Dry mechanical capture, the adhesive is no longer structural (recommended).** Nut insert and trigger block are seated dry (or with a gap-filling adhesive that is allowed to crack) and held only by metal:
  - Nut insert: the hook against lift (TRIG-FIX: 454 N, bearing 69.4 MPa, cantilever bound 230.5 MPa vs Sy 503); the shoulder against outboard drag (R9b FE 236.3 / 250 MPa, margin 5.5 %); the inboard wall against inboard drag (flat between the two 0.3 chamfers about 0.25 mm: 0.30 × 1039.6 / (6.55 × 0.25) = 190 MPa vs 250, hand calc); tip and deep floors in compression.
  - Trigger block: the roller always pushes it into its pocket (floor compression ≤ 72 MPa, 7075 backing von Mises ≤ 219 MPa); lips against lift (≈ 160 N from the FE, TRIG-FIX bound 180 MPa on 380 N); pocket ends against the ±0.005 friction.
  - Costs: R9c ("bond alone ≤ 10 MPa") is replaced by those bearing checks, and lock line 42 is reworded ("captured mechanically, bond not counted"). Both are rule edits, so they are Gabriel's. Still to verify in a design task: the insert root and tip with the bond lost over the whole s 0…1.345 with the hook reacting (TRIG-03 checked s ≤ 0.6 only), and the inboard-wall flat height on the drawing.
- **(b) No insert: integral hardened catch.** Nut in one piece of through-hardened tool steel, same outline and tip (TRIG-FIX tip FE scaled: 750.8 / 871.3 MPa vs 763.5 / 1000, valid only if Sut ≥ 2000 MPa, `assumed`). The trigger block becomes part of a steel trigger, or is screwed through both halves. No bond anywhere. Costs: changes the lock's nut material (7075-T6); wire-EDM or grinding by a supplier (money, outside manufacturing); nut mass about ×2.8.
- **(c) Keep the bond and preload it into compression. Rejected on numbers:** the heel bond's tension resultant is 1.32 kN (600 N, nominal) and the pocket opens 42 µm at the hook. A clamp at the heel would need > 1.3 kN preload, or ≥ 0.05 mm of interference under the hook on hardened steel, in a 6.6 mm nut. A softer, thicker bond (t 0.08, E_a 2) still leaves 143+ MPa on the nut heel and 63 MPa on the block end.

### Reproduce (pass 2)
```
python docs/trigger_chk2/chk2v2_closing.py run        # 18 runs, ~2 min, 4 workers -> audit_out/chk2v2/closing.json
python docs/trigger_chk2/chk2v2_closing.py tables     # -> chk2v2_closing.json (+ geometric all-poses gap)
python docs/trigger_chk2/chk2v2_peel_fullnut.py       # 36 combos + 6 convergence, ~20 min, 2 workers (memory)
python docs/trigger_chk2/chk2v2_peel_fullnut.py one 2 gap   # one combo, per-case print
python docs/trigger_chk2/chk2v2_peel_block.py         # 8 runs, ~12 min, 2 workers
python docs/trigger_chk2/chk2v2_thin.py               # ~1 min
python docs/trigger_chk2/chk2v2_sections_fe.py        # ~2 min
```
`chk2v2_peel_nut.py` is the geometry and clamped-cut variant the whole-nut model builds on (`one 1` reproduces the clamped-cut figures quoted in P2.2).

### Decisions (pass 2)

1. **Peel judged on the whole nut and the whole trigger, not on clamped cuts.** Alternatives: pass 1's clamped cut (it gives a lower peel, 148–232 MPa, and the same opening hook gap), or Winkler (cannot see the lip bending). The whole part is the load path the latch has. Its string force agrees with the twin (string / N_ns 0.61 vs 0.59), and it is the higher, so conservative, of the two models that agree on the mechanism.
2. **No fix chosen here** (options in P2.4). The acceptance makes any failure a `needs_human` card, and every working fix either edits a rule (R9c, §E as written in the lock line 42) or changes the nut material and how it is made (lock §3, money). The card is in the result block.
3. **Bond-in-place pivot pins** reported, not judged. They are not latch inserts, and the radial load goes through metal contact; they are named on the card so that one decision covers all bonded joints.

---

## Pass 1 (TRIG-03 layout, 2026-12-02). Superseded where pass 2 differs.

Verification only, on the TRIG-03 final layout (`docs/trigger_v3/trigger_v3_trig03_final_spec.json`, v3b16, nut bore B(-185.9867, 16.0)). No rule, threshold, test or part was changed.
Loads are `simulated` (2D latch twin, v3b16 envelope N_ns); stresses are `assumed` (2D plane-strain FE and hand calcs); the adhesive constants are `assumed`. Nothing here has been measured.

**Verdict: two FAILs need Gabriel (sections 1 and 2); the thin-section table (section 3) has no stress failure.**

| check | result | governing number |
|---|---|---|
| R12 closing with the real midarm eye | **FAIL** | the eye blocks the nut at +1.34° (twin: −4.58°): no capture at μ 0.05 / 0.15 / 0.30; closer bushing 0.39 mm into the nut |
| Insert peel, AUDIT_STANDARD §E ("never peel") | **FAIL** | nut insert, deep floor 1 bond-thickness from the inboard end: **166 MPa** tension (t 0.05, E_a 3, walls unbonded, 600 N, μ 0.30), converged 164.8 / 166.1 / 166.8 MPa over 3 meshes |
| Thin sections < 2.0 mm (nut 7075-T6, sear 4140, trigger halves 7075-T6) | listed, none over its limit | least margin: nut insert tip 758.3 MPa vs 763.5 (TRIG-03 FE); nut bore ligament 1.127 mm at about −152 MPa nominal |

---

### 1. Nut closing on the real midarm eye (R12)

Script: `docs/trigger_v3/trigchk2_closing.py`. Results: `docs/trigger_v3/trigchk2_closing_tables.json`.

**Model.** The twin closes the nut with the closer rod and closer bushing. At the rear pin it uses a legacy R3.0 "rear bushing". In the CAD, the only body at the rear pin inside the nut band (nut |y| ≤ 3.30) is the PlateMidarmV2 / _M thin zone, |y| ≤ 2.5 after CAD-03 centring. The script replaces the rear bushing with the real midarm outline: the y-slab section from `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json`, the R4.0 eye blending into the plate profile. The outline turns with the real linkage (P(−229.89, 6.0), crank R86.4, midarm L125.4; +21.6° at the rear stop) and is wrapped around `latch_contact` at run time. A static frame-B overlap check agrees with the sim's frame mirroring (nut at its rear-stop angle: 0.38–0.42 mm² overlap).

| variant (517 N; 600 N for the fixes) | μ 0.05 | μ 0.15 | μ 0.30 | interference during closing | min push | nut at rear stop |
|---|---|---|---|---|---|---|
| twin as audited (R3.0 rear bushing) | captured | captured | captured | 0 | 32.93° | −4.58° |
| **real eye, CAD R4.0** | **not captured** | **not captured** | **not captured** | **0.39 mm** (closer bushing into nut) | 32.93° | **+1.34°** |
| real eye, TRIG-22 Ø5 option (R4.75) | not captured | not captured | not captured | 0.39 mm | 32.93° | +1.34° |
| real eye, no closer rod / bushing | not captured | not captured | not captured | 0 | n/a | +46° (eye never reaches the open nut: 1.58 mm away) |
| fix (a) eye relieved, R4.0 and R4.75 | captured | captured | captured | 0 | 32.93° | −4.58° |
| fix (b) nut relieved, against R4.0 and R4.75 | captured | captured | captured | 0 | 32.93° | −4.58° |

- **The contact is not the R4 eye circle.** It is the plate profile just behind the eye, 5.4 to 6 mm from the pin, where the eye blends into the top edge. It meets the nut's bottom R8 periphery at B(−188.5, 8.4). That is why growing the eye to R4.75 changes nothing. Run 1's "relieve the eye to ≤ R3.3" (05_review.md, a circle about the pin) does not describe this geometry.
- The 0.038 mm reported at μ 0.30 in every captured row is at t = 120 mm, during firing, not closing. It is TRIG-03's inherited dry-μ 0.30 string-squeeze report, and that case does not release on any route.
- R12 margin with either fix: push 32.93° against 12° (+20.9°). This number comes from the closer bushing, the same as in TRIG-03.

**Fixes (both run in the sim, 0.3 mm clearance = the twin's `midarm_clear_mm`):**
- **(a) Relieve the midarm top edge behind the eye:** 1.51 mm² per plate, at most 0.96 mm deep (0.66 mm with no clearance). The eye ring is not cut: the least ligament stays 2.42 mm at the Ø3.1 bore. On TRIG-22's Ø5 option (R4.75 eye, Ø5.1 bore) the relief takes the ring to R4.29, leaving **1.74 mm (< 2.0)**. This is a PlateMidarmV2 / _M edit, on Gabriel's own midarm edit list.
- **(b) Relieve the nut's bottom periphery:** 1.03 mm², at most 0.96 mm deep (0.66 mm with no clearance), inside B x −190.14…−187.89, z 8.39…9.86. The 7075 under the pocket floor stays ≥ 2.69 mm and the cut is 4.91 mm from the bore. It works against both eye sizes. Insert peel moves from 166 to 169 MPa (+2 %).
- **(c) Make the eye the closer by design:** not available today. The eye never touches the open nut (1.58 mm gap at the rear stop), so a new eye lobe would have to reach the nut's front face. Not sized.

**Other items in the spec.**
- *Closer bushing orientation:* CAD-03 and CAD_CHANGES_2026-12-01 (`closer_bushing_warning`) already record it. In its modelled orientation (5.9 mm tall in the 4.2 mm `Parallel14` slot) it cannot ride the straight slot. It must turn with its long side along the slot. The twin still uses the legacy `bush_upper_plate_C` polygon. Not re-derived here.
- *Physical nut stop (Ø3 dowel in the "empty MidPlate2 hole B(−184.79, 19.82)"):* this does not exist. CAD-12 shows the "hole" is the concave R1.5 face of `Fillet2` on SliderBody_MidPlate2, at |y| 7.5…10.5, outside the nut band (±3.3). A dowel there cannot stop the nut. No stress is computed for a part that cannot touch.
- *CAD-03 rear-stop interference between PlateMidarmV2 and the trigger halves* (271.7 / 262.4 mm³, CAD-03 report): that was the CAD trigger. The v3 trigger cuts the midarm keep-out (`trigger_v3_midarm_keepout.json`, 0.3 mm clearance), so it is not a closing item.

### 2. Bonded inserts in the normal direction (peel)

Script: `docs/trigger_v3/trigchk2_peel.py`. Tables: `docs/trigger_v3/trigchk2_peel_tables.json`.

**Model (nut catch insert).** 2D plane-strain continuum: the steel insert (TRIG-03 §4.3 geometry: 1.25 heel, 0.80 tip, root land, 0.25 chamfer), a continuum epoxy layer, and 7075-T6 on the **real nut outline**. The nut lip is free on the R8 periphery and clamped toward the pivot (clamp at s −5.5 / −6.0 / −6.5 moves the result 188 → 175 → 166 MPa at the end cell and 124 → 120 MPa at 0.2 mm in). The load is an elliptic Hertz patch, a = 0.05, of N_ns / 6.4 mm at each dowel position s −0.015 … 1.345, plus friction ±μN. Both friction directions are run at every position: latched, creep out and in, release slide, pull-away. The sweep covers t 0.02 / 0.05 / 0.08, tip fit 0 / +0.02, E_a 2 / 3 GPa, ν 0.38. The walls (inboard end, shoulder face) are run either bonded ("butter floors and walls") or unbonded.
**Equilibrium check:** floor bond normal forces sum to −158 N/mm, against 158 N/mm applied.

**Winkler recovered as the limit, and why Run 1's number is replaced.**
- Winkler springs on the same insert give **32.5 / 41.0 MPa** at 600 N, μ 0.30 (t 0.05 / 0.02), in the range of Run 1's 37–57.
- The continuum on a rigid pocket gives **27 / 38 MPa**.
- Hetényi's semi-infinite beam (0.134 Pβ) gives **27.5 / 34.6 MPa** by hand.
- The real 7075 lip under the insert is a cantilever from the nut body. Under N_ns it bends, and the steel insert bonded on its tension face behaves like a doubler: the peel and shear peaks sit at the insert's inboard end (s −3.90), where the lip root is. The rigid and Winkler models cannot see this.

**Nut catch insert, 600 N (517 N in brackets), envelope over t / fit / E_a, cells more than one bond thickness from a bond end (the corner cell is singular):**

| walls | line | peel tension MPa, μ 0.05 / 0.15 / 0.30 | compression MPa (allow 70–100) | shear MPa | length in tension |
|---|---|---|---|---|---|
| unbonded | deep floor (heel) | 88–150 / 99–174 / **119–213** (102–184 at μ 0.30) | ≤ 63 | **129–384** | 1.25–1.31 mm |
| unbonded | tip floor | ≤ 3 | **276–451** (tip-end bond corner, dowel at s 1.2–1.345) | ≤ 129 | ≤ 0.08 mm |
| bonded | inboard wall | 416–822 / 450–885 / **505–988** | ≤ 114 | ≤ 126 | 1.16 mm (whole wall) |
| bonded | shoulder wall | 95–123 / 99–129 / 106–139 | — | ≤ 27 | 0.39 mm |
| bonded | deep / tip floor | 13–39 / 9–20 | 35 / 458 | 66 / 131 | 2.94 / 0.55 mm |

- **Convergence** (h_min 0.02 / 0.01 / 0.005, 2 / 4 / 8 bond rows, about 10k / 31k / 103k nodes):
  - Unbonded walls, nominal (t 0.05, E_a 3): deep-floor peel 164.8 / 166.1 / 166.8 MPa.
  - Unbonded walls, t 0.02: 234.0 / 214.6 / 211.3 MPa.
  - Bonded walls, inboard wall: 695 / 688 / 694 MPa (t 0.05) and 985 / 988 / 983 MPa (t 0.02).
- **Tension at the latch itself** (s −0.015, μ 0.30, unbonded walls, nominal) already reaches about 109 MPa on the heel. The deep floor is in tension in every phase: latched, both creep directions, release and pull-away.
- **Tilt (2–5.6 mrad):** the line load at one y end is ×2.62 / ×4.39 (`handcalc_review.misaligned`). That factor applies to the contact-local values (tip compression). It is not applied to the lip-bending peel, which comes from the whole lip moment.
- **Meaning:** every bond line in this joint goes into tension. The magnitude is far above any epoxy's tensile strength (about 30–50 MPa, `assumed`), so the heel bond, or a wall bond if the walls are buttered, should be expected to crack at the first full-load cycle.
  - The R9c average-shear rule (9.47 MPa at 983.8 N) is still met, but the peak shear at the heel is 129–384 MPa. R9c is not edited here.
  - With the heel debonded, TRIG-03's "bond-lost, s ≤ 0.6" FE case is the remaining state. Past s ≥ 0.94 the insert has no equilibrium without the bond (TRIG-03 tipping cases), and that is exactly where Gabriel's epoxy-only retention relies on the bond.

**Other bonded inserts:**

| insert | method | peel (600 N) | compression | note |
|---|---|---|---|---|
| Trigger blade 0.65 in the 0.50 pocket (N_st 418.3 N on 5.4 mm, pre-break max) | Hetényi end-load beam on a rigid pad, checked against the nut continuum within 2–10 % | **15.8 / 19.8 MPa** (t 0.05 / 0.02), at about 1.5 mm from the release end | end pressure 2Pβ ≈ 236 MPa, above the 70–100 allowable | lower bound: the 1.2 mm 7075 pad's own bending (the nut-lip effect) is not modelled. **FAIL §E** |
| Sear tail dowel Ø2 in a > 180° seat (227° wrap, 0.6 proud) | Winkler ring, M(E_a) and G_a, rigid 4140 and dowel | **13 MPa** at the seat lips with the load on the seat axis, 26 MPa with it 30° off | 32 MPa | the dowel is captive in the plane (wrap > 180°), so lip debond does not change the load path. It is still tension under §E. |

**Fixes for peel (numbers at 600 N, μ 0.30):**
- **(a) Capture the nut insert's heel mechanically** (undercut or dovetail inboard wall, or a 7075 hook over the heel). The capture must hold about **442 N** of lift at the inboard end (381 N at 517 N). The bond then carries only shear and compression. This reopens Gabriel's 12-02 20:40 epoxy-only decision, so it is his call.
- **(b) No bonded insert: an integral catch.** Make the nut in one piece from through-hardened tool steel, with the same outline and tip. Bond peel goes away. The tip carries TRIG-03's 758.3 / 880.0 MPa against 763.5 / 1000 (valid only if Sut ≥ 2000 MPa). It must be ground or wire-EDM cut (not the Genmitsu), and it changes the lock's nut material (7075-T6).
- **(c) Not enough alone:**
  - A 4140 nut body with the bonded insert: peel 67–171 MPa.
  - A softer, thicker bond (t 0.08, E_a 2): 119 MPa.
- The trigger blade and the tail dowel need the same choice. Options: blade captured in an undercut pocket, or accept the captive tail dowel as is.

### 3. Part sanity: loaded sections under 2.0 mm

Method:
- Morphological opening with R1.0 on the final spec outlines (spec arrays, frame B).
- The pin bores and dowel holes are added as circles.
- Every component under 2.0 mm is listed with its load path.

Materials per DESIGN_LOCK §3: nut 7075-T6 (Sy 503), sear 4140 heat-treated (Sy ≥ 655 normalized, `assumed`), trigger halves 7075-T6.

| part / location (frame B) | section mm | loaded by | stress (600 N unless noted) | limit / status | why it is that thin |
|---|---|---|---|---|---|
| Nut: catch insert tip (steel, s 0.94–1.445) | 0.80 (0.79 min) | N_ns at the catch edge | TRIG-03 FE 758.3 MPa at 517 N, W 6.4 (843.6 MPa/kN class); 880.0 MPa at 600 N | 763.5 fatigue / 1000 static: margin 0.7 % / 12 % | 0.45 rebate over the 7075 step (R5 backing); TRIG-03 auditor: face mesh conservative |
| Nut: 7075 step under the tip, outboard of s 0.94 | 0.0–1.0 (runs out at R8) | tip bearing | bond/7075 contact 276–451 MPa at the tip-end bond corner (section 2) | above R9b 250 (rule not edited); R5 < 1.0 here (known since TRIG-03) | R8 periphery crosses the step top |
| Nut: pivot-bore ligament to the outer land relief | **1.127** | sear-load bending through the nut (auditor TRIG-03.5) | −152 MPa nominal (beam cut, 600 N env), −300…−460 MPa with a hole Kt of 2–3; 50 % overload −228 nominal | Sy 503 compression: SF 1.1–1.7 at Kt 3–2 | R11 relaxed by TRIG-03 (s_in 3.90 for R9c length); FE not run here |
| Nut: front horn of the string hook, z 25–27 | 1.89–1.97 (1.09 at the tip, z 28, unloaded) | string bearing (600 N) | bending at z 24.05 on the two cheeks (3.6 wide): 171 MPa, with shear von Mises 211 MPa | Sy 503: SF 2.4; 0.1 under → 186 MPa | CAD NutV2 outline (lock §2), R1.5 groove + 3 mm slot |
| Nut: bottom periphery cusp B(−188.5, 8.4) | 0.61 (corner) | no load path (convex corner) | — | — | NutV2 outline; removed by closing fix (b) |
| Nut: land-relief shoulder corner B(−188.8, 14.6); edge slivers at (−189.8, 17.8 / 19.9), (−188.3, 13.8) | 0.18–0.48 (corners) | no load path | — | filed square shoulder: machinability only | engrave + file features |
| Sear (4140): pivot boss wall (R3.05 about Ø3.05) | **1.525** | pivot reaction ≤ N_ns + N_st = 1430 N, 10.5 mm wide | lug net 45 MPa, with Kt 3 about 134 MPa; bearing 45 MPa | Sy ≥ 655: SF ≥ 4.9 | boss fixed by the midarm keep-out arc R9.4 |
| Sear: lock-pin hole wall (Ø1.5 at r 4.3) | **1.548** | lock pin ≈ 812 N (pull_model R9d: 229.7 MPa double shear) | bearing 77 MPa, tear-out 37 MPa | SF ≥ 8 | pin radius fixed by the cheek layout |
| Sear cheeks: nose-dowel hole wall (2 × 1.75) | **1.797** | N_ns 1011.5 N | bearing 94.0 MPa (R9b), root bending 164.6 MPa (R9d), +3 % for the TRIG-03 envelope | 250 (R9b) / Sy ≥ 655 | TRIG-03 note (≥ 1.798) |
| Sear: tail-dowel seat wall (R2.0 boss − R1.0 seat) | 1.0 | N_st 418 N into the seat | bearing 23.1 MPa (R9b); wall in compression | SF > 20 | 227° wrap for capture |
| Sear: corner wedges at (−201.5, 1.1) and (−198.0, 2.0) | 0.32–0.49 | no load path | — | machinability | keep-out arc R9.4 meeting the seat-boss tangents |
| Sear: CAD Ø1.6 blind hole (0.201 mm mouth / 1.167 mm floor) | — | — | — | **not in the v3 sear**: the mouth B(−206.53, 12.53) is 4.9 mm outside the v3 outline | the spring seat must be re-placed in the trigger CAD task (Run 1 options: wall 1.0 / Ø1.2 / tail flat) |
| Trigger: pocket end wall at the blade release end, B(−198.6, 0.5) | 0.55 | blade drag only if the blade bond is lost (μN_st 125 N) | bending about 115 MPa, bearing 46 MPa | Sy 503: SF 4.4 | face-plane clearance R3.5 around the blade |
| Trigger: sliver at the blade's lower end, B(−199.3, −1.6) | 0.18 | none while bonded | — | **machinability: will break off** (engrave + file) | same clearance cut |
| Trigger: rear tab at the Ø4.2 × 1.0 spot face, B(−226.5, 7.7 / 5.9) | 0.13–0.38 (edge slivers); 2.19 under the spot-face floor | spring seat only (nothing modelled bears on it, CAD-09) | — | not loaded | CAD spot face, |y| < 2.1 |
| Trigger: pad corner at the cut line, B(−195.2, −3.1); near the sear clearance B(−206.6, 7.5) | 0.47 / 0.64 (corners) | no load path | — | — | keep-out chord / sear clearance cut |

**R9c on TRIG-03's final width** (bond alone, μ 0.30, worst chamfer length 4.8686 mm):
- N_ns 983.8 N: **9.47 MPa** at w 6.4 (margin 5.3 %), 9.18 MPa at w 6.6.
- N_ns 847.7 N: 8.16 / 7.92 MPa.
- At the segment rule length (4.9186 mm) and 983.8 N, w 6.4: 9.38 MPa.

### 4. Reproduce

```
python docs/trigger_v3/trigchk2_closing.py twin,eye40,eye475,eye40_only 517            # about 1 min, 4 workers
python docs/trigger_v3/trigchk2_closing.py eyerel,eye475rel,nutrel,nutrel475 517,600   # about 3.5 min
python docs/trigger_v3/trigchk2_peel.py                                                # about 2 min, 4 workers
```
