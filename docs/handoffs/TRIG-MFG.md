# TRIG-MFG handoff: trigger parts made the way Gabriel can make them

**Status: ready (re-scoped by the coordinator 2026-12-03 14:25).** TRIG-MFG delivers:
- the trigger halves and release block, made flat with metal-only retention. Every check passes (§2, §5.1–5.2).
- the end-mill nut pocket study (newD) and its finding: with the glue at zero, the 7075 lip under the catch insert fails in bending. It fails on the current TRIG-FIX layout (566 MPa) and on the end-mill pocket (1530–1548 MPa), against Sy 503, converged L1 → L2 in the same model (§2, §3).

The nut fix is TRIG-NUT's (`run2/specs/TRIG-NUT.md`). That split answers the earlier stop for Gabriel. Nut and insert rows (§5.3) stay on hold.

Labels: loads are `simulated` (TRIG-FIX run maxima, N_ns 1039.6 / 895.8 N, N_st 380.4 / 327.6 N). Stresses are `assumed` (2D plane strain FE, rigid unilateral contact, glue counted as zero, TRIG-CHK2 pass 3's solver unchanged). Nothing is measured. The bearing width is W 6.56 mm (DESIGN_LOCK §3 insert band 6.56–6.58; pass 3 used 6.55).

## 1. What changed (proposed geometry)

- **Nut + insert (design "newD", `docs/trigger_mfg/nut_geom.py`):**
  - The insert heel is flush with the catch face (no 0.40 step), 1.25 thick, and its inboard end is a full round R0.625.
  - The pocket is one profile-through cut, Ø1 end mill from one face (reach ≥ 6.8 mm, long-neck): round end R0.625, slot 1.25 (≥ 1.2 for Ø1), shoulder relief R0.60 into the deep floor, 0.15 × 45° chamfer on the tip-floor edge (replaces the square root notch), hook tip break 0.05.
  - The 0.85 slot and its Ø0.8 side mill from both faces (P3-3) are gone. No Op2.
  - Lift is held by the hook face plus the top of the round end. Inboard by the round end. Outboard by the shoulder. Down by the tip and deep floors. Sideways by adhesive (Gabriel).
- **Trigger halves + release block (variant "pin", `docs/trigger_mfg/block_geom.py`):**
  - The ground steps and 0.8 lips (out of plane, second operation) are gone. The block is one wire-EDM profile, 7.0 wide.
  - Pocket corner K: R0.60 fillet (Ø1). The block gets a matching 0.65 × 45° chamfer. The end wall stops at v 1.60 and is chamfered to the face, which removes the 0.04–0.18 sliver that pass 1 said would break off.
  - Lift and up-the-back: a Ø1 m6 hardened dowel, L 9.30, through a Ø1.05 wire hole in the block. It sits in Ø1 H7 flat-bottom holes, 1.20 deep from each half's recess floor (|y| 3.50 → 4.70–4.75). They are plunged with a Ø1 end mill in the same set-up as the recess.
  - Halves in y at the block: the block sits on TRIG-03's pad, outside the CAD outline. Each half is y 0–5.25 there (the lobe band; decision D5). The recess is cut from the inner face to |y| 3.50, which leaves a 7075 cheek at |y| 3.50–5.25 whose edge is 0.15 behind the block face. The flat-bottom wall to the outer face is 0.50–0.55.
  - Floor (−v), end wall (+u), recess floors (±y) and dowel: metal in every direction.

## 2. Results table

| part | check (600 N μ 0.30 unless noted) | before (pass 3 / TRIG-FIX) | after (TRIG-MFG) | limit | verdict | tag |
|---|---|---|---|---|---|---|
| insert | lift: hook bearing, glue zero | 225.9 N on 0.58 flat: 59.5 MPa | 211.5 N on the 0.215 straight hook flat: **150.0 MPa** (the round-end top also carries lift) | 250 | PASS (margin 76 → 40 %) | simulated / assumed |
| insert | inboard stop | riser 311.8 N on 0.25: 190.4 MPa | round end 336.0 N: 41.0 MPa on the projected Ø1.25; conformal Hertz peak at 0.02 radial clearance **219.7 MPa** (b 0.148, 13.6°) | 250 | PASS (improves) | assumed |
| insert | outboard stop (shoulder) | 311.8 N on 0.24: 198.4 MPa | 328.4 N on 0.28: **178.8 MPa** (D12 corner N: 180.3) | 250 | PASS (improves) | assumed |
| insert | down (floors) | tip floor 1218.9 N, deep floor 879.7 N | tip floor 1251.1 N (+2.6 %) over a 0.98 touching length (was 0.81); deep floor 0 | Sy 503 (compressive) | PASS | assumed |
| insert | tip, fatigue 517 N / static 600 N | 755.3 / 876.3 MPa | ×1.0047 / ×1.0049 (same mesh, L2; L1 1.0053): **758.8 / 880.6 MPa** | 763.5 / 1000 | PASS (fatigue margin 1.1 → 0.6 %) | assumed |
| insert | rebate root | 687.4 MPa bound (TRIG-03 FE, s ≤ 0.6) | new/old 0.963 on the same mesh: bound holds | 763.5 | PASS | assumed |
| nut | bore ligament, notch to bore (pass 2/3 box) | 1.70 mm, max tension 362.6 MPa | 1.70 mm, ×1.024 → **371.2 MPa** | Sy 503 | PASS (SF 1.39 → 1.36) | assumed |
| nut | pocket end to bore ligament | 1.92–1.94 mm | 1.87 mm (R11 ≥ 1.5 kept); the old square corner (vm 2169, singular) is gone; vm 0.3 mm from contact ≤ 440 | Sy 503 | PASS | assumed |
| nut | **lip under the insert, top surface at the shoulder relief** | not boxed in pass 3. Same mesh, old design: **563 / 566 MPa** (L1 / L2) tension 0.31 mm below the deep floor at s −3.0 (no contact within 0.3 mm); near the square shoulder corner 587 / 445 / 363 at 0.1 / 0.2 / 0.3 mm | **1430–1496 / 1530–1548 MPa** (L1 / L2) max principal at the relief bottom (local s −1.7…−1.4, z 1.88), 0.8 mm from any contact; hand check: 856 MPa nominal bending in the 1.73 lip × Kt ≈ 1.7 | Sy 503 / UTS 572 | **FAIL** (old: FAIL at 566) | assumed |
| nut | hook over the heel (7075) | vm p95 133 | vm p95 198, max 225 | Sy 503 | PASS | assumed |
| nut | closing on the real midarm eye (R12) | least gap 0.300, push 32.93°, captured / released ×6 | outer outline unchanged (pocket internal; the 0.05 hook break is on the catch-face side) → **not re-run, unchanged** | gap > 0 | PASS | simulated |
| block | floor bearing (with the dowel hole meshed) | 139.3 MPa (corner N 141.1) | **161.4 MPa** (corner N 163.5); without the hole: 161.4 | 250 | PASS (margin 44 → 35 %) | assumed |
| block | end wall | 57.5 N | 57.46 N | 250 MPa (7.1) | PASS | assumed |
| block | lift / up-the-back backstop | lips: 0 N needed; bound 180 MPa on the full 380 N | 0 N needed (seated LCP at all 7 roller points). The rows below are bounds with the full N_st on the dowel | — | PASS | simulated |
| dowel | shear (double), 600 N run / corner max (517 N) | — | **242.2 / 245.4** (208.6 / 211.2) | 600 (hardened, assumed) | PASS (margin 59 %) | assumed |
| dowel | bending, arm e_max/2 = 0.625 (uniform cheek bearing, upper bound) | — | **1210.9 / 1226.8** (1042.8 / 1056.2) | 1500 (≈ 0.75 × UTS 2000 at 58–62 HRC, assumed) | PASS (margin 18 %) | assumed |
| halves | 7075 cheek bearing on the dowel, least engagement 1.00 (tolerance stack) | — | **190.2 / 192.7** (163.8 / 165.9) | 250 | PASS (margin 23 %) | assumed |
| halves | 7075 cheek shear-out toward the face (lift), ligament 0.375 from the Ø1.010 hole to the cheek edge | — | **253.3 / 256.6** (218.1 / 220.9) | 290.4 (503/√3) | PASS (margin 12 %) | assumed |
| halves | wall behind the dowel hole bottom (flat bottom, \|y\| 4.70–4.75 → 5.25) | — | 0.50–0.55 mm, carries no load (sideways is held by the recess floors) | > 0, no breakthrough; a twist-drill point would leave 0.20, so the hole is flat-bottomed | PASS | drawing |
| block | hole bearing / hole wall tear-out (wall 0.425) | — | 51.8 / 63.9 | O1 60 HRC | PASS | assumed |
| block | 7075 behind the block | vm p95 242.7 | 262.8 | Sy 503 | PASS | assumed |
| block | roller line of action inside the backed floor | u 1.57–2.16 in 0.91–3.68 | u 1.57–2.16 in 0.909–3.091 | inside | PASS | simulated |

Sources:
- `docs/trigger_mfg/mfg_nut_fe.json`: `runs` = contact resultants, `tip_common_grid` = old vs new on identical meshes.
- `docs/trigger_mfg/mfg_nut_lip.json`: the lip peak and where it is.
- `docs/trigger_mfg/mfg_block_fe.json`: `pin_L2`, `pinhole_L2`.
- `docs/trigger_mfg/nut_geom.py`: the ligaments.
- `docs/trigger_mfg/block_geom.py` `dowel_check()`: the dowel and cheek rows. The tolerance spread is block 6.99–7.00, holes 1.20–1.25 and dowel 9.25–9.30, giving end play 0.09–0.25 and engagement 1.00–1.25 per side. Both the run max (380.4 N) and the D12 corner max (385.4 N) are given, at 600 N and at 517 N.

The code reproduces pass 3's shoulder and riser (311.85 N) exactly. Its old-design hook is 261.5 N against pass 3's 225.9: the gap sets and notch details differ. So every before/after comparison above is made with this code on both geometries, or by ratio.

**TRIG-CHK1 sear-contact rows are unchanged:**
- The catch face, R0.1 edge, tip 0.80, nose, end chamfer, rebate root, shoulder position and every pivot are identical lines (`nut_geom.py`, common to old and new).
- The tilt chain is pin play only (TRIG-FIX §4). The pocket is now one set-up instead of TRIG-03's Setup 2, so its contribution is no worse.
- So R9a (≤ 2901 MPa at 1.3 mrad), R7, R8 (15.04–29.93 N) and R12 stand.

## 3. Why the nut fails, and why no corner change fixes it

- With the glue at zero, the steel insert cannot carry tension. Between the shoulder (s −0.95) and the hook end (s −2.9), the only 7075 left under the latch load is the lip below the pocket: 1.89 thick (old) or 1.73 at the relief (new).
- The tip-floor load (1251 N at s ≈ 0.7) bends that lip with its top surface in tension.
  - In the old design the heel pressed on the deep floor right at the shoulder (880 N). That cut the moment, but the lip still reaches 566 MPa.
  - Any end-mill corner at the shoulder must keep the 0.28–0.30 shoulder bearing face. With a 1.25 heel, that leaves only a relief ≥ R0.6 dug ≥ 0.6 into the lip top. The relief removes the heel support and puts a notch where the tension is highest.
- Checked and rejected (geometry, no FE needed):
  - fillet + chamfered insert corner: the chamfer needs legs ≥ 0.6 and eats the whole 0.30 shoulder face;
  - 45° keyhole: leaves a 45° knife edge at the bottom of the shoulder face;
  - raised relief: each 0.1 mm saves ~10 % but the shoulder flat drops below 0.2 → > 250 MPa;
  - insert lobe filling the relief: the notch opens under this tension, so the lobe lifts off;
  - deeper heel (1.85, design "new"): shoulder kept, but the lip is thinner along its whole length.

## 4. Corner list (seen along y; `docs/trigger_mfg/corner_list.json`)

Two independent passes per part:
- a morphological closing of the 7075 region with discs of R0.59 and R1.09;
- an explicit list of the concave arcs and kinks of the drawn outlines.

| part | corner | R | tool | note |
|---|---|---|---|---|
| nut (new pocket) | pocket inboard end, full round | 0.625 | Ø1 | 1.25 slot: Ø2 cannot enter (heel thickness is latch geometry) |
| nut (new pocket) | shoulder relief | 0.60 | Ø1 | forced by the 0.30 shoulder face. **This is the failing section (§3)** |
| nut (new pocket) | hook tip, tip-floor edge | convex 0.05 / 0.15 × 45° | — | convex 7075 edges |
| nut outline | seg 8, 10 (boss flanks), seg 50 (relief B flank) | 1.047 / 1.055 / 1.055 | Ø2 (R1.00) | TRIG-03 generator's Ø2 radius (`TOOL_R = 1.05`). Kept: R1.1 would add ≤ 0.03 mm of metal into a validated clearance |
| nut outline | seg 20, 33–40, 47 | 1.29–4.40 | Ø2 | |
| nut outline | 26 kinks of 3–22° | blend R1.1 in the sketch | Ø2 | deviation ≤ 0.020 mm |
| nut outline | 5/6 (89.8°), 59/1 (112.9°), 2/3 | — | — | steel–7075 junctions or the insert's own (EDM) outline, not cut corners |
| nut, closing R0.59 | — | — | — | **empty**: no corner under R0.6 anywhere |
| trigger halves | K fillet (block recess) | 0.60 | Ø1 | R0.6 is the variant checked by FE. R1.1 would fit geometrically: the backed floor would end at u 2.64, still beyond the 2.16 intercept, but the end-wall stop would shrink to 0.50 and the block chamfer would grow to 1.15. Not run here, so R0.6 stays until an FE run confirms R1.1 |
| trigger halves | seg 11, 29, 31, 129 | 1.048–1.076 | Ø2 | generator radius, kept as above |
| trigger halves | 23 other concave arcs | 1.11–54.8 | Ø2 | |
| trigger halves | 26 kinks ≤ 16.9°; 138/1 (31.5°) | blend R1.1 | Ø2 | dev ≤ 0.043 mm |
| trigger, closing R0.59 | — | — | — | **empty** (old design: 0.173 deep at K) |
| sear (4140, outsourced) | seg 3 / 8 / 12 | 9.40 / 1.056 / 1.053 | ≥ R1 suits any online CNC | 13/14 and 15/1 (45°) sit 3.0 from the roller axle: the roller–lug junction, not cut corners. Fork slot floor corners: R ≥ 0.5 is acceptable, as long as the Ø6 roller clears. Nothing changed |

## 5. Drawing table (CAD-D format, frame B)

This supersedes `docs/cad/CAD-D.md` §3.5–3.6 and `docs/cad/CAD-D/trigfix_lines_arcs.md` for the trigger halves and block. **§3.2–3.3 (nut, insert) stay as drawn until TRIG-NUT closes (§6). Do not cut the nut rows below yet.**

### 5.1 Trigger halves (7075-T6): block recess, replaces the lips
| Feature | Frame B |
|---|---|
| Half thickness at the block | each half y 0–5.25 over the pad and block footprint (lobe band; D5). Outer-face edge breaks ≤ 0.5 there |
| Block recess | as CAD-D §3.5 in-plane (7075 face plane 0.15 behind the block face), **no lips, no steps**. Cut from each inner face (y 0) to the recess floor at \|y\| **3.50 +0.01/0**. The floors hold the block sideways; the cheek \|y\| 3.50–5.25 stays |
| Floor/end-wall corner | fillet **R0.60** (Ø1), centre (−197.8856, −1.4685), (−197.3073, −1.6286) → (−198.0457, −2.0467) |
| End wall | stops at v 1.60, chamfer (−199.0094, −1.7799) → (−199.3171, −1.9541) to the 7075 face. The 0.04–0.18 sliver is gone |
| Dowel holes | Ø1.000 H7 (+0.010/0) at (−198.0791, −0.8558). Depth **1.20 +0.05/0 measured from the recess floor \|y\| 3.50** (bottom at \|y\| 4.70–4.75), **flat bottom** (Ø1 end-mill plunge, same set-up as the recess). Wall to the outer face 0.50–0.55 |
| Corner K (reference) | (−197.4674, −2.2068) |

### 5.2 Release block (O1, 58–62 HRC, hardened before shaping)
| Feature | Frame B |
|---|---|
| Face arc, release arc, spine, back | as CAD-D §3.6, unchanged |
| Lower back corner | chamfer **0.65 × 45°** (−197.2940, −1.5804) → (−198.0939, −2.0334), replaces the 0.1 break at K |
| Width | 7.0, one profile, **no ground steps** |
| Dowel hole | Ø1.05 +0.01/0 through, centre (−198.0791, −0.8558), wire-EDM (start hole), least wall 0.425 |
| Dowel | Ø1 m6 hardened (58–62 HRC), **L 9.30 −0.05/0**: an ISO 8734 Ø1 × 10 ground to length, or a configurable-length pin. A standard × 10 does not fit: the cavity is 9.39–9.50 |

### 5.3 Nut and insert (newD, **on hold**: fails §3)
Lines and arcs in `docs/trigger_mfg/drawing_table.json` (`part` insert / nut pocket). Kept for the record.

### 5.4 Supplier notes (steel parts; cheapest source, e.g. PCBWay)
- **Release block:** O1 (1.2510) or D2 (1.2379), hardened 58–62 HRC before shaping, blank ground to 7.00 −0.01 with faces parallel ≤ 0.005. Profile and Ø1.05 hole by wire-EDM with skim cuts. Face arc R6.0 and release arc R1.5 ±0.01, other edges 0.1 break. Qty 3.
- **Catch insert:** tool steel hardened **58–61 HRC** before shaping, blank ground to **6.56–6.58**, profile by fine-wire EDM with skim cuts (R0.1 catch edge, R0.12 root). Tip 0.80–0.81, catch face flat ≤ 0.005. Qty 5–10; the pocket is milled to the best one. **Do not order until the nut is decided.**
- **Sear (4140 Q&T):** CNC milled; internal corners ≥ R1.0 (all drawn ≥ R1.05). Pivot Ø3.000 H7, roller axle Ø2 H7, fork slot 5.2 wide. Nothing changed.
- **Block dowel:** Ø1 m6 hardened 58–62 HRC, length 9.25–9.30. Order it at that length (configurable-length dowel), or buy ISO 8734 Ø1 × 10 and grind 0.70–0.75 off one end, square. Qty 5.
- **Other dowels and pins** (Ø2 × 7, Ø3 × 10 ISO 8734; Ø3 h5 pivot pins): catalogue parts.
- **Roller:** as TRIG-FIX §5.3 (ground drill bush).

## 6. Hand-over to TRIG-NUT

- **TRIG-MFG (this task):** the trigger halves and block (§5.1–5.2), the corner list, the sear note, and the nut-lip finding (§2–3).
  - The finding is converged L1 → L2: old 563 / 566, newD 1430–1496 / 1530–1548 MPa.
  - It is reproduced on the TRIG-FIX layout in the same model and mesh family (`mfg_nut_lip.py`, `mfg_nut_fe.py ...:c`).
- **TRIG-NUT** (`run2/specs/TRIG-NUT.md`) starts from it: the lip check, glue at zero, the tip-floor load 1251 N, and the rejected corner fixes in §3.
- The §5.3 nut and insert rows stay on hold until TRIG-NUT closes.

## Decisions

- **D1. Block: dowel through the block (variant "pin")**, chosen over:
  - a round lobe in an R1.1 hole: 7075 vm p95 560 MPa;
  - a semicircle relief at K: floor 191 MPa.
  It keeps every in-plane direction metal and drops the second operation. The floor margin falls 44 → 35 %: the R0.6 fillet the rule forces at K is the cause, and both alternatives are worse.
- **D2. The R1.05 outline corners stay** (Ø2 cuts R1.05). Raising them to R1.1 adds metal into validated clearances for no machining gain.
- **D3. The nut is not fixed here.** The only end-mill pocket that keeps the shoulder bearing fails the lip, and the lip check fails on the current design too. The coordinator's re-scope (12-03 14:25) gives the fix to TRIG-NUT. This task hands over the converged finding (§6).
- **D5. Halves are 5.25 thick at the block. The dowel hole is 1.20 deep, flat-bottomed, with a 9.30 dowel.** The last pass had a 1.55-deep hole and an ISO 8734 Ø1 × 10, with no half thickness behind them.
  - Why 5.25: no file gives the pad's y-extent. The CAD lobe edge nearest the block, 4.65 mm away, is full thickness (the y 0 and y 5.25 outlines coincide there), and the dowel is 19.1 mm from the pivot, inside the lobe band's 23.9 mm reach. TRIG-FIX's lips at |y| 2.75–3.5, flush with the face plane, already needed 7075 beyond |y| 3.5.
  - Why not 1.55 deep: the hole would end at |y| 5.05, leaving 0.20 flat-bottomed, and a drill point would break through. A × 8 dowel would give 0.5 engagement and 380 MPa bearing, a fail. A through hole would let the dowel walk out sideways.
  - What 1.20 / 9.30 gives: wall 0.50–0.55 and engagement 1.00–1.25. Cheek shear-out 256.6 vs 290.4 MPa, and dowel bending 1227 MPa, lower than at 1.55 (arm 0.78 → 0.63).
  - Cost: one dowel ground to length.
  - If CAD-D1 finds the plates cannot clear |y| 5.25 over the pad, stop and re-size. In the 3.75 band the cheek is 0.25 and no blind hole fits.

- **D4. Old vs new compared on identical meshes** (`mfg_nut_fe.py ...:c`, `PolyNut(common=...)`), not across meshes. Across meshes, mesh noise (±2 %) was larger than the effect (+0.5 % on the insert tip).

## Reproduce
```
python docs/trigger_mfg/nut_geom.py                     # geometry checks
python docs/trigger_mfg/mfg_nut_fe.py old:2 newD:2      # contact table (~40 min)
python docs/trigger_mfg/mfg_nut_fe.py old:1:c newD:1:c old:2:c newD:2:c   # same-mesh tip / sections
python docs/trigger_mfg/mfg_nut_lip.py 1 ; python docs/trigger_mfg/mfg_nut_lip.py 2   # lip peak location
python docs/trigger_mfg/mfg_block_fe.py pin:2 pinhole:2
python docs/trigger_mfg/block_geom.py                    # block checks + dowel_check() (dowel, cheek)
python docs/trigger_mfg/corner_list.py ; python docs/trigger_mfg/drawing_table.py
```
