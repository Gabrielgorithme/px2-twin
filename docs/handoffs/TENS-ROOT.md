# TENS-ROOT handoff: the Tensioner wing root, checked (verdict, convergence, hand check, options)

Scope of this session (coordinator, 12-04 04:50): the verdict and the evidence from the committed FE and hand checks,
at most 2 new FE runs to settle convergence or a disputed peak; the detailed redesign and the frame-B CAD change list
go to a follow-up task **TENS-ROOT2** (list in section 7).

Files (all in `docs/tens_root/`): `root_fe.py` (3D TET10 FE, half model, per kN of cable), `geom.py` (CAD-export
geometry and mesh-boolean variants: today, new, O2, O3, O3w), `geom_occ.py` (exact OCC solid for the redesigned root
N4), `converge.py` (local mesh halving), `fe_runs.jsonl` (every run), `report.py` → `report.json` (convergence and
margins), `hand_check.py` → `hand_check.json` (root), `wing_hand.py` → `wing_hand.json` (wing at the slot end, this
session), `clearance.py` / `clearance2.py` (clearances in every pose of the CAD export pack).

Model, labels: FE `simulated` (TET10, nodal-averaged von Mises, 6061 E 68.9 GPa, ν 0.33 `assumed`; linear, so the
stress per kN holds in 7075); supports `assumed`: the rear block's outer face clamped by the handle cheek (M4×30
through-bolt and riser screws) + mirror plane. Load as TENS-OPT: M6 shank bearing on the slot wall, cable height
(z 20.0) above the wing mid-plane (15.45) as a couple through the knob flange (top, R3.2–7.5) and the washer (bottom,
R3.2–6.0). Cable tensions (TENS-OPT's twin + BAL-03 after-shot model, `simulated`, E 35 GPa `assumed`, E40 = ×40/35):

| Setting (knob) | 154 gr shot E40, N | rear stop E40, N | one dry fire at the cam's limit, N (EA kN) |
|---|---|---|---|
| today (a) B(−188.19, 27.68) | 1498 | 640 | 1610 (280) |
| (b) B(−190.50, 38.50) | 1708 | 753 | 1701 (271) |
| (c) C B(−196.95, 39.99) | 1830 | 805 | 1700 (266) |

Allowables `assumed` (handbook, as AS-SIZE): yield 6061-T6 276 MPa, 7075-T6 503 MPa. Margin = yield / stress
(DESIGN_LOCK §21 / §2: one dry fire with no yield).

## 1. Verdict (plain)

- **Today's part fails.** Its S-shaped root reaches **633 MPa at a 154 gr shot at E40** (converged FE, real stress,
  not a singularity): margin **0.44 in 6061-T6, 0.80 in 7075-T6**; one dry fire at EA 280: 680 MPa (0.41 / 0.74).
  The rear stop passes (208 MPa: 1.33 / 2.41). Making today's part in 7075 is not enough. AS-SIZE's audited 123 MPa
  (margin 2.25) is withdrawn: it took a flat 15.2 × 5.1 ear root and missed the thin S.
- **TENS-OPT's new wing on today's S root fails worse**, at (b) and at (c), in both materials: (b) 694 MPa (0.40 /
  0.72), (c) 1269 MPa (0.22 / 0.40) at a shot (coarse mesh, but failing by 1.4× to 4.5×, and the hand check says
  the same or worse). The S cannot carry the knob moved outward-rearward.
- **A solid root fixes the root in 7075-T6, not in 6061-T6.** The best option that fits (N4: a solid 2.5D block
  in place of the S, ≥ 1.04 mm from every part in every pose) gives at (c) **373 MPa at a shot** (converged, −1.0 % on the last halving): margin **1.35 in 7075-T6, 0.74 in 6061-T6**; rear stop 215 MPa (2.34 / 1.28); dry fire at EA 266: 347 MPa (1.45 / 0.80), no yield up to EA 462 kN in 7075. One corner of the N4 model (the front end of the fillet under the plate) is a sharp edge in the model and is not resolved (section 4): TENS-ROOT2 gives it a real radius and re-checks it.
- **The wing plate itself fails at (c), in every option, even in 7075-T6**: about **550 MPa at a shot** at the empty
  end of the take-up leg of the dog-leg slot, just behind the knob (margin 0.50 / 0.92). Converged this session (−3 % from a 0.8 mm to a 0.15 mm mesh there): a real notch stress. At (b) the wing
  holds in 7075 (332 MPa, 1.52) and not in 6061 (0.83).
- **So: neither today's part nor the new wing passes as drawn.** The direction that passes (section 6): **7075-T6,
  the N4 solid root, and more wing material round the end of the take-up leg** (TENS-OPT's nose R9.45, or a shorter
  leg); sized and drawn in TENS-ROOT2.

### Margins, 154 gr shot / rear stop / one dry fire (finest mesh of each series; real peaks only)

| Part, setting | location | MPa shot / RS / dry fire | 6061-T6 | 7075-T6 | largest dry-fire EA without yield, kN, 6061 / 7075 |
|---|---|---|---|---|---|
| **today, (a)** (L3, converged) | root (S, front end) | 633 / 208 / 680 | **0.44** / 1.33 / 0.41 | **0.80** / 2.41 / 0.74 | < 75 / 152 |
| today, (a) | wing (empty slot end) | 382 / 145 / 411 | 0.72 / 1.91 / 0.67 | 1.32 / 3.47 / 1.23 | 130 / 372 |
| new wing, S kept, (b) (L0) | root (S, rear end) | 694 / 495 / 691 | 0.40 / 0.56 / 0.40 | 0.72 / 1.02 / 0.73 | < 75 / 125 |
| new wing, S kept, (b) | wing (knob bearing edge) | 332 / 167 / 330 | 0.83 / 1.65 / 0.84 | 1.52 / 3.01 / 1.52 | 170 / 508 |
| new wing, S kept, (c) (L0) | root | 1269 / 689 / 1179 | 0.22 / 0.40 / 0.23 | 0.40 / 0.73 / 0.43 | < 75 / < 75 |
| **N4 solid root, (c)** (L2, converged) | root (r_out fillet at the wing / rear plan corner) | 373 / 215 / 347 | 0.74 / 1.28 / 0.80 | **1.35** / 2.34 / 1.45 | 154 / 462 |
| N4 solid root, (c) (L2, converged) | wing (empty end of the leg) | 534 / 215 / 496 | 0.52 / 1.28 / 0.56 | **0.94** / 2.34 / 1.01 | 81 / 276 |

"Largest EA" by AS-SIZE's log-linear rule on the band 75 / 300 / 1200 kN; "< 75" = yields below the band's soft end.
The cam limits the crossbow's dry fire at EA 266–280 (TENS-OPT §9), so the Tensioner should at least match that.
(b) with N4 was not run: every N4 per-kN hand value at (b) is 0.58–0.89× its (c) value (hand_check.json) and the (b) load
is 0.93× the (c) load, so (c) governs.

## 2. Convergence (local mesh halving at the peaks, peak = largest real root peak, MPa per kN of cable)

Level 0: h 0.6 mm over the root box, 0.8 at the knob, 1.6 far; each level adds balls of half the size (0.3 / 0.15 /
0.075 mm) at the previous level's peaks. Memory: every run ≤ 2.7 GB (limit about 4 GB).

| Series | level | tets | root, brace / rear stop | change on the last halving, % | wing, brace / RS | peak memory GB |
|---|---|---|---|---|---|---|
| today @ (a) | L0 | 37 435 | 360 / 279 | – | 255 / 226 | – |
| | L1 | 58 547 | 394 / 291 | 9.5 / 4.1 | 252 / 224 | – |
| | L2 | 98 275 | 409 / 310 | 3.7 / 6.7 | 254 / 224 | 2.02 |
| | **L3** | 134 695 | **422 / 325** | **3.3 / 4.8 ✔** | 255 / 226 | 2.71 |
| N4 @ (c) | L0 | 60 243 | 200 / 259 | – | 301 / 273 | 1.33 |
| | L1 | 89 194 | 206 / 260 | 2.9 / 0.3 | 300 / 272 | 1.89 |
| | L2 (this session) | 132 072 | **204 / 267** | **−1.0 / +2.9 ✔** | 292 / 267 | 2.71 |
| new @ (b), new @ (c), O2, O3, O3w @ (c) | L0 only | 39–54 k | see section 5 | not converged: used as rankings only | | ≤ 2.4 |

N4's rows are its real root peaks; its front corner B(−201.0, 12.4, 17.9), a sharp edge of the model, read 206 / 240 / 332 (brace) and 321 / 392 / 549 (rear stop) at L0 / L1 / L2 and is listed as singular in section 4. The wing column is the slot-end peak, refined at L2 with its own balls.

**Today's root is converged** (< 5 % on the last halving in both load cases). The peak sits at the same place at
every level, B(−199.2, 16.0, 18.6): the S's concave top fillet (R5.0, fitted on the CAD section) at the joggle's
front end, a finite radius, so a real stress.

## 3. Hand check next to the FE (independent, `hand_check.py`, `wing_hand.py`)

**Today's root as a curved strip** (the S's neck measured on the CAD section: t 1.78 mm at x −208, L 17.04 mm along
x, inclined 33.7°; free body = wing + knob outboard of the neck; plate bending × Winkler curved-beam factor Ki 1.11
for the R5.0 top fillet, in-plane bending, axial, thin-strip torsion, all added: an upper-side surface von Mises):

| Case, per kN | plate bending | in-plane | axial | torsion τ | hand vM | FE (finest) | FE / hand |
|---|---|---|---|---|---|---|---|
| (a) brace | 152 | 56 | 19 | 90 | **290** | 422 (L3) | 1.46 |
| (a) rear stop | 103 | 4 | 13 | 137 | **271** | 325 (L3) | 1.20 |
| (b) brace, S kept | 144 | 47 | 18 | 268 | 516 | 406 (L0) | 0.79 |
| (c) brace, S kept | 140 | 105 | 18 | 468 | 857 | 694 (L0) | 0.81 |
| (c) rear stop, S kept | 79 | 172 | 10 | 718 | 1272 | 856 (L0) | 0.67 |

The hand check and the FE agree on the physics and the order: at today's knob the S fails by plate bending across its
1.8 mm wall (290 vs 422 per kN: the FE adds the stress raiser where the S ends at x −199.5, which a uniform strip
cannot see); with the knob moved out to (b)/(c) the cable's line passes behind the short root and **torsion of the
thin S** takes over (468–718 per kN), which no outline change can fix. Both say fail by a wide margin; AS-SIZE's
flat-root formula gave 82 per kN.

**N4 solid root, hand** (Peterson stepped flat bar Kt fitted, `assumed`; three sections: A = the 5.1 mm top block cut
at y 12.5 in its own plane, B = where the wing leaves the block at y 19.5, C = the full 10.1 mm deep block):

| Case, per kN | A (Kt 1.99) | B (Kt 1.64) | C | governs | FE root peak | 
|---|---|---|---|---|---|
| (c) brace | 117 | 117 | 33 | **117** | 204 (B: r_out fillet, B(−214.9, 20.6, 18.05)) |
| (c) rear stop | 176 | 123 | 45 | **176** | 267 (A: rear plan corner, B(−217.8, 12.7, 17.9)) |
| (b) brace / rear stop | 68 / 140 | 98 / 110 | 21 / 35 | 98 / 140 | not run |

The hand check finds the same two places as the FE (B at a shot, A at the rear stop) but reads 1.5–1.7× low (117 vs 204, 176 vs 267 per kN): the fitted stepped-bar Kt and the straight cuts miss the 3D shoulder at the block's corners. The FE governs; with the hand values N4 would pass in 6061 too (214 MPa at a shot, 1.29), with the FE it does not (0.74).

**Wing at the empty slot end, hand** (`wing_hand.py`, new this session): the wing plate cut by straight lines through
the FE peak point at every angle; free body = the piece holding the knob; nominal at the peak = axial + in-plane
bending + the cable-height couple's plate bending (upper side); the critical cut is reported.

| Case | critical cut, net width | nominal at P, per kN (axial / in-plane / plate bending) | FE per kN | FE / nominal |
|---|---|---|---|---|
| today (a), brace | 120°, 9.45 mm (two ligaments either side of the slot) | 133 (20 / 5 / 108) | 255 | 1.92 |
| today (a), rear stop | 114°, 9.34 mm | 135 | 226 | 1.67 |
| N4 (c), brace | 165°, 9.62 mm (4.6 mm round the leg end + 5.0 mm) | 110 (17 / 4 / 89) | 301 | 2.74 |
| N4 (c), rear stop | 163°, 10.08 mm | 81 | 273 | 3.36 |

## 4. Singular points and the wing's ~550 MPa

**Singular, reported apart (kept out of every margin):**

| Where | Series | MPa per kN (brace / RS, L0) | Why singular (evidence) |
|---|---|---|---|
| B(−199.4, 17.0, 15.0–17.9): plan corner where the kept S meets the new outline | new, O2, O3, O3w | up to 881 / 732 | a sharp 90° concave corner the mesh-boolean model creates (the real part has today's radius there); not in the exact-geometry N4 |
| B(−198.5, 17.0, 17.95): O3's front notch | O3, O3w | 542–547 / 1059–1090 | sharp re-entrant notch of the O3 block; removed in N4 (the "notch" N4 build, superseded) |
| TENS-OPT's joggle-front cusp | TENS-OPT model | 810 | cusp of TENS-OPT's simplified model; not present in this task's CAD-export geometry (today's L3 peak converges 1.5 mm away) |
| B(−201.0, 12.4, 17.9): N4's front end of the r_in fillet and lower block, under the plate's underside | N4 | 206 → 240 → 332 / 321 → 392 → 549 (L0 → L1 → L2) | the peak grows +16 % then +38 % per halving (accelerating, the signature of a sharp re-entrant edge); the model's lower block ends 0.3 mm behind the top block's front with no radius. **Not a pass:** the real part needs a radius there, and TENS-ROOT2 re-checks it with that radius |
| knob contact (r ≤ 4.5 mm about the knob axis) | all | – | bearing of the M6 shank: AS-SIZE's hand check (slot-end bearing, shear-out), kept |

**Real (converged, finite radius):** today's S root (§2). N4's root away from its front corner: 200 / 206 / 204 (brace) and 259 / 260 / 267 (rear stop) per kN over three levels, the r_out fillet where the wing leaves the block and the rear plan corner (R2.0): converged, real. The wing at the leg end: 301 / 300 / 292 per kN, converged, real.

**The wing's ~550 MPa against TENS-OPT's 82 MPa.** They are not the same number at the same place:
1. **82 MPa is AS-SIZE's flat formula** (a 15.2 × 5.1 ear root, bending + in-plane + torsion, no notch) applied by
   TENS-OPT §3 to the (b) widened wing (now superseded) **at the wing's root line**, at (b), 1708 N. It never looked
   at the slot.
2. **The 550 MPa sits at the empty end of the take-up leg** (leg end L B(−201.39, 37.69), peak B(−203.6, 39.8),
   top face, on the slot wall), 6.8 mm from the knob at C, at (c), 1830 N (×1.07). The leg runs rearward-inward from
   C, straight into the path from the knob to the root: a cut through its end leaves **9.6 mm of net section**
   (4.6 mm of ligament round the leg end + 5 mm beyond the dial), so the nominal stress there is already **110 MPa per
   kN = 201 MPa** at a shot, dominated by the cable-height couple (the cable 4.55 mm above the wing's mid-plane,
   89 of the 110).
3. **FE / nominal = 2.7**: the slot end's notch (Peterson, a semicircular slot end in a plate, about 1.7–2.2) plus
   the local bending under the washer, whose modelled pressure ring (R6.0) ends 0.8 mm from the peak. Today's part
   shows the same mechanism at its own slot end (5.07 mm behind the knob) with FE / nominal 1.7–1.9.
4. It is a **real notch stress, not a singularity**: the slot end is a R3.05 radius (finite), and this session's run refined it from 0.8 to 0.15 mm there (balls 3.0 / 0.3 and 1.5 / 0.15 mm at the peak): 301 → 292 per kN (−3 %), same point.
   Its size depends on how the knob's couple goes into the plate (the washer and flange pressure patches are
   `assumed`), which is the one input that could still move it by tens of percent; it cannot remove it: the net-section nominal alone
   is 201 MPa at a shot (73 % of 6061's yield), and any slot-end notch factor above 1.37 fails 6061, above 2.5 fails 7075.

## 5. Options compared so far (at (c), the governing setting; masses for the whole part, both wings)

Mass from the half model's volume × 2 (chamfers not modelled; 6061 2.70, 7075 2.81 g/cm³ `assumed`).

| Option | what changes physically | root, shot MPa (mesh) | root margin 6061 / 7075 | min clearance, any pose | mass 6061 / 7075, g | verdict |
|---|---|---|---|---|---|---|
| today's part, (a) | – | 633 (L3) | 0.44 / 0.80 | 0.3 (reference) | 32.3 / 33.6 | fails |
| new wing, S kept | TENS-OPT's force-line wing T2', dog-leg slot | 1269 (L0) | 0.22 / 0.40 | ≥ 0.5 (TENS-OPT) | 38.0 / 39.6 | fails |
| O2: S filled underneath to y 13.9 | a fill under the S | 736 (L0) | 0.38 / 0.68 | **0.06** (slider out-plates) | 39.3 / 40.9 | fails, and hits |
| O3: solid 2.5D root, outer face y 19.5 | the S replaced by a solid block | 603 (L0) | 0.46 / 0.83 | **0.08** | 41.7 / 43.4 | fails, and hits |
| O3w: O3 with outer face y 21.0 | thicker block | 429 (L0) | 0.64 / 1.17 | **0.07** (sliders, handles 0.15) | 42.4 / 44.1 | 7075 only, hits |
| **N4: solid root, exact geometry** (geom_occ DEFAULT) | solid block, top z 17.9–23 / lower z 12.9–18 between the wing's rear and inner edge lines, r_in 1.6, r_out 1.5, plan corners R1.5–3.0, front kept 0.5 mm off the slider out-plate | 373 (L2, converged) | 0.74 / **1.35** | **1.04** (strings), 1.17 (M3×35), 1.28 (out-plate) | 42.3 / 44.0 | root passes in 7075 (front corner to radius and re-check); wing fails at (c) |
| N4w: N4 with outer face y 21.0 | thicker | not run | – | **0.001** (secondary strings) | 43.4 / 45.1 | hits the strings: dropped |
| O5 / N5: root carried rearward to x −222.4 | longer root (TENS-OPT's suggestion) | not solved (O5 mesh slivers) | – | 0.39 (out-plates), 0.69 (handles) | 40.9 / 42.6 (+1487 mm³ per half) | under 0.5 clearance as built: dropped |
| material only: 7075-T6 | same part | as the row above it | ×1.82 on every margin | – | +4 % | not enough alone (today 0.80) |

The simple option (today's part in 7075) does not pass; the simple root fills (O2, O3) collide with the slider
out-plates that run 0.3 mm under today's S, which is why the S is thin in the first place: the root has to grow
**inboard over the central plate and in plan**, not downward, which is what N4 does.

## 6. Recommended direction

**7075-T6 Tensioner, N4's solid root, and the wing thickened round the end of the take-up leg.**
- 7075-T6: every option fails in 6061 at a shot by 1.6× or more; Gabriel already machines 7075 (cam, trigger parts).
- N4: the only root that fits (clearance ≥ 1.04 mm) and passes in 7075 at the converged real peaks (1.35 at a shot, 2.34 rear stop, dry fire to EA 462 kN).
- The wing at the leg end: the same in every root option (292–305 MPa per kN), so it is a wing fix: TENS-OPT's nose
  R9.45 (6.4 mm of ligament instead of 4.4) cut the wing peak at C from 298 to 213 per kN in TENS-OPT §10
  (→ 390 MPa at a shot, 7075 margin 1.29); or a shorter take-up leg, or a larger washer under the wing (spreads the
  couple). TENS-ROOT2 picks one.
- Mass: about 44 g for the whole part in 7075 with N4 (today 32.3 g in 6061): +12 g, of which +6 g is TENS-OPT's
  larger wing and +4 g the solid root.

## 7. What TENS-ROOT2 must do (follow-up, created by the coordinator)

1. **Close the N4 root's convergence** at the front corner only (the rest is converged, section 2): model the real corner and put a real radius (≥ R1.1, or the r_in fillet run out) on any
   re-entrant edge the converged run leaves singular; give the margins at (b) and (c), shot / rear stop / dry fire,
   6061 and 7075.
2. **Fix the wing at the leg end**: compare nose R9.45 round the leg (TENS-OPT §10), a shorter leg, a larger washer;
   one FE each at (c) with the wing refined there; check the couple's load model (washer and flange pressure) against
   one stiff-washer contact variant; target ≥ 1.0 at a 154 gr shot E40 and dry fire ≥ the cam's EA 266 kN in 7075.
3. **Every Tensioner function with numbers before and after** (TENS-OPT §11's list: tensioning range, dog-leg slot
   and take-up, clearances in every pose, assembly order, mounting to the body, mass).
4. **Machinable lying flat** (DESIGN_LOCK §6): N4's lower block and the r_in / r_out fillets are on both faces of the
   plate: say which set-up makes each, and change what needs a second set-up (the r_in fillet under the plate is cut
   from below; the r_out on the wing top from above).
5. **Frame-B CAD change list for CAD-A3**, adding to TENS-OPT §12 (T1', T2', F1, F2 kept): the root block outline with
   design-intent dimensions (geom_occ DEFAULT gives the numbers), the fillets and chamfers to restore, material 7075-T6
   (T3').
6. Restate AS-SIZE's Tensioner rows (today's part: ear root 123 MPa withdrawn, section 1) and the Tensioner's dry-fire
   capability.

## Decisions

1. **The S root is condemned on today's part on the converged FE, not on the coarse one.** today @ (a) converged to
   3.3 / 4.8 % at L3 (0.075 mm balls) and the curved-strip hand check gives the same failure (290 vs 422 per kN).
   Alternative: wait for a converged run at (b) and (c) with the S kept. Not needed: it fails there by 1.4–4.5× on
   the coarse mesh and the hand check is worse still (torsion of the 1.8 mm strip).
2. **(c) governs; (b) not run for N4.** Every N4 hand section at (b) is 0.58–0.89× its (c) value and the load 0.93×. Alternative: run
   (b) too; spent the two allowed runs on convergence and the disputed wing peak instead.
3. **The wing peak at the empty slot end is counted as real.** Evidence: finite R3.05 radius, net-section hand nominal
   already 201 MPa at a shot, and the refined run moved it −3 % (converged). Alternative: treat it as a load-application artefact and ignore it; rejected:
   the nominal alone is 73 % of 6061's yield, and the slot end's notch factor (1.7–2.7 here) puts it over.
4. **Options needing > 0.5 mm clearance moves are dropped (O2, O3, O3w, O5, N4w),** not redesigned: they hit the slider
   out-plates, handles or strings. Alternative: move those parts; that disturbs finished parts (section 0: least
   disturbance).
5. **The redesign and the CAD change list go to TENS-ROOT2** (coordinator's narrowing, 12-04 04:50); this file gives
   the direction (7075, N4, wing at the leg end) and the to-do list.
