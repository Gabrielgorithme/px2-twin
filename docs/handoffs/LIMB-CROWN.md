# LIMB-CROWN: a gentler retainer crown (rocker R 10 / R 140 / R 15), drawn in CylLimbRetainerStock

Labels: geometry `CAD` (drawn and read back 2026-12-11), loads `simulated` (the twin's p2_sized states, LIMB-ROOT's
`loads.json`), limb E `measured` (35 nominal), every other limb property `assumed` (LIMB-ROOT section 3), TPU modulus
`assumed`, stresses `simulated`. Nothing here is validated.

## Plain verdict for Gabriel

- **The crown is now a rocker and the limb passes under it.** At full draw the limb's skin under the crown is squeezed
  to **−0.75 %** (limit 0.77 %), against −0.99 % on the old crown (simulated). The surface shear drops from 21–24 MPa
  to **about 10 MPa** (limit 15). The pressure on the limb drops from 72 MPa to **18 MPa**.
- **What the rocker is:** the top of the retainer is no longer an R 40 with a tight blend. It is a small R 10 nose
  (where the limb rests when the bow is braced), a long, nearly flat **R 140** face on which the limb rolls during the
  draw, then a short R 15 and a 0.6 mm edge break into the existing sides. It is symmetric, so one stock part still
  serves both the Top and the Bottom retainer. It fits inside the existing boss: same height, same holes, same
  squeeze on the limb.
- **Why not simply a bigger radius:** the boss is only 11.4 mm wide. A single R 60 still squeezes −0.81 %, and an R 80
  (−0.78 %) leaves the limb within 1° of the edge. A big radius only helps where the limb actually sits at full draw,
  so the R 140 is put there. No pad is needed.
- **At the rear stop (cocking peak) the squeeze reads −0.78 %, just above 0.77 %:** WARN only, as decided
  (DESIGN_LOCK 2). The old crown read −1.02 % there.
- **The margin is thin: 0.77 / 0.75 = 1.03 at full draw.** It is converged (a finer mesh gives −0.752 %). Over the
  material range it stays between −0.746 and −0.755 %; E 40 gives −0.751 % and the pre-squeezed cushion −0.756 %. It does not depend on the resin guess.
- **The draw is unchanged:** peak draw force +0.8 % (312.6 → 315.0 N with the elastic root), stored energy −0.01 %,
  bolt speed −0.01 % (simulated). The twin's own numbers don't move, because the twin clamps the limb rigidly and never
  sees the crown.
- **Cushion:** the CAD still overlaps the TPU by about 0.85 mm at rest (0.85–1.13 mm over the draw, LIMB-ROOT's read),
  not the 0.50 mm in DESIGN_LOCK. Modelled as preloaded, see section 4.
- **To make it:** turn the post as before, then mill the crown with a Ø6 ball end mill in passes along the post
  (`docs/cad/LIMB-CROWN.md`).

## 1. Options (LIMB-ROOT's 2D CalculiX model, nominal material, μ 0.2)

Method for the compression face under the contact: LIMB-ROOT 5d. Bending part = quadratic fit of the face strain
1.5–4 mm either side of the contact. Contact part = orthotropic half-plane term −(√(E1/E2) − ν12)·p/E1 on the FE
pressure (−0.0048 %/MPa). That sum matched LIMB-ROOT's converged third mesh within 0.3 %. The base grid alone
under-reads it (shown for reference). "Smooth-crown end" = the slope where the crown stops being a usable radius (the
start of an R ≤ 1 edge break). Spare = that minus the limb tangent at the front of the contact (≥ 2° required).
Boss limit: the face ends at ±5.708 from the apex (Sketch4, read 12-11), so a profile must reach its end slope within
that.

| Option | Profile (front half from the apex) | Full draw: compression face, % (bending + contact) | Rear stop, % (WARN) | Tension face full / rear, % | p max full, MPa (FE width / 25 mm flat) | τ max, MPa | Contact s full | Tangent full / rear, deg; smooth-crown end; spare | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| today (LIMB-ROOT, CAD R 40 + Fillet2) | R 40 ±0.55, blend R 13–16 | **−0.99** (−0.68 −0.31), converged | −1.02 | 0.688 / 0.715 | 64.6 / 72.0 | 21.4 | 16.2–16.7 | 3.04 / 3.16; 16.9; 13.7 | FAIL comp, FAIL τ |
| (a) R 60 | R 60 to the boss end (5.46°), R 1 break | −0.807 (−0.673 −0.134) | −0.835 | 0.684 / 0.711 | 28.0 / 31.3 | 9.9 | 18.0–18.9 | 3.10 / 3.24; 5.46; 2.22 | FAIL comp |
| (a) R 80 | R 80 to the boss end (4.09°), R 1 break | −0.782 (−0.670 −0.112) | −0.809 | 0.682 / 0.709 | 23.4 / 26.1 | 9.9 | 19.0–20.1 | 3.17 / 3.32; 4.09; **0.78** | FAIL comp, FAIL slope |
| (b) R 120 | R 10 to 2.3°, R 120 to 4.0°, R 5 to the side | −0.766 (−0.679 −0.087) | −0.792 | 0.687 / 0.714 | 18.2 / 20.4 | 10.1 | 16.0–17.5 | 2.98 / 3.14; 4.0 (R 5 beyond); 0.86 | pass comp (margin 0.5 %), slope short of 2° on the R 120 |
| (b) R 150 | R 10 to 2.5°, R 150 to 3.9°, R 5 to the side | −0.766 (−0.675 −0.092) | −0.779 | 0.688 / 0.714 | 19.2 / 21.4 | 10.0 | 15.8–17.3 | 2.96 / 3.12; 3.9; 0.78 | full-draw contact rides on the R 10 / R 150 junction (pressure bump); slope short |
| **(b) b3, the pick** | R 10 to 2.0°, R 140 to 3.7°, R 15 to 5.6° (drawn 5.94°), R 0.6 into the side | **−0.751** (−0.674 −0.076) | −0.777 | 0.685 / 0.711 | 16.1 / 18.0 | 10.2 (rear 9.9) | 17.0–18.6 | 3.07 / 3.24; 5.6; **2.53 / 2.36** | **PASS** (comp margin 1.025, τ 1.47, slope 2.36°) |
| (c) pad | not modelled | – | – | – | – | – | – | – | not needed: (b) passes. A 0.5–1 mm PU pad would add creep and wear (`assumed`, unknown) to a part that now works bare metal-on-limb |

Every b3 state and case (nominal unless named):

| Case | Compression face, % (bending + contact) | Tension face, % | p max, MPa (FE / flat) | τ max, MPa | Tangent, deg (spare to 5.6°) | Verdict |
|---|---|---|---|---|---|---|
| brace | −0.340 (−0.178 −0.163) | 0.181 | 34.0 / 38.0 (on the R 10 nose) | 11.6 | 0.55 (5.05) | PASS (τ margin 1.29) |
| full draw | **−0.751** | 0.685 | 16.1 / 18.0 | 10.2 | 3.07 (2.53) | PASS |
| rear stop | −0.777 | 0.711 | 16.1 / 18.0 | 9.9 | 3.24 (2.36) | WARN (cocking peak, accepted) |
| shot (154 gr peak) | −0.314 (−0.156 −0.158) | 0.159 | 33.0 / 36.9 | 11.1 | 0.46 (5.14) | PASS |
| full, soft material (E2 6.5, G12 2.8) | −0.755 | 0.687 | 14.0 / – | – | – | PASS |
| full, stiff material (E2 12, G12 4.8) | −0.746 | 0.684 | 18.0 / – | – | – | PASS |
| full, mesh ×2 (0.05 mm, 32 through the thickness) | −0.752 (FE alone −0.752) | 0.685 | 16.1 / – | – | – | PASS (base −0.751: converged) |
| full, E 40 | see the drawn table: −0.751 | | | | | PASS |

**Re-run on the drawn geometry** (`b3_drawn`, Sketch4 read back from the saved part: R 15 runs to 5.938°, the R 0.6
meets the side line). These are the verdict rows:

| Drawn crown, state | Compression face, % (bending + contact) | Tension face, % | p max, MPa (FE / flat) | τ max, MPa | Tangent, deg; spare to 5.94° | Verdict |
|---|---|---|---|---|---|---|
| brace | −0.342 (−0.177 −0.164) | 0.181 | 34.4 / 38.5 | 11.6 | 0.56; 5.38 | PASS |
| **full draw** | **−0.750** (−0.674 −0.076) | **0.685** | 16.1 / 18.0 | 10.2 | 3.08; 2.86 | **PASS** (comp margin 1.027, tension 1.12, τ 1.47) |
| rear stop | −0.777 (−0.701 −0.076) | 0.711 | 16.1 / 18.0 | 9.9 | 3.24; 2.70 | WARN on comp only (cocking peak, accepted); τ, slope PASS |
| shot (154 gr) | −0.315 (−0.156 −0.159) | 0.159 | 33.3 / 37.2 | 11.1 | 0.46; 5.48 | PASS |
| full draw, E 40 | −0.751 (−0.673 −0.078) | 0.686 | 17.2 / 19.2 | 10.9 | 3.11; 2.82 | PASS |
| rear stop, E 40 | −0.778 (−0.701 −0.078) | 0.712 | 17.2 / 19.2 | 10.8 | 3.28; 2.66 | WARN on comp only |

The drawn crown and b3 agree within 0.002 points everywhere: the profiles differ only beyond 5.6° of slope.
For reference, the old crown with the cushion in this run: −1.020 % (base mesh plus hand term), τ 23.4 MPa. On the
old crown the cushion added about 0.03 points against LIMB-ROOT's −0.99 %.

Sensitivity (rule 2): the material range moves the full-draw value by −0.004 / +0.005 points, E 40 by −0.001, the
preloaded cushion by +0.005. μ was
not re-run on the rocker: LIMB-ROOT measured ±0.02 points for μ 0.1–0.3 on the old crown, with the contact part
four times larger. All of these are under 1 %, i.e. negligible, checked. The one input inside 10 % of a limit is the
full-draw compression face itself (margin 2.5 %), which is why the profile was tuned to the full-draw contact
(section 6, decision 3).

## 2. Drawn geometry (`docs/cad/LIMB-CROWN.md`, record `data/cad_snapshots/2026-12-11_LIMB-CROWN_retainer_crown.json`)

Sketch4 of CylLimbRetainerStock, read back from the saved part (x = height above the post axis, y = s − 15.3429):

| Arc | R, mm | From slope, deg | To slope, deg | y from → to, mm | Centre (x, y) |
|---|---|---|---|---|---|
| Arc6 (nose) | 10 | −2.0 | +2.0 | −0.349 → +0.349 | (−5.150, 0) |
| Arc7 / Arc10 (rocker) | 140 | 2.0 | 3.7 | 0.349 → 4.498 | (−135.071, ∓4.537) |
| Arc8 / Arc11 | 15 | 3.7 | 5.938 | 4.498 → 5.081 | (−10.331, ±3.530) |
| Arc9 / Arc12 (edge break) | 0.6 | 5.938 | 80 (side line) | 5.081 → 5.610 | (3.991, ±5.019) |

Apex 4.85 above the post axis (n −2.150), as before. Fillet2 deleted (its corners are gone). Fillet1 and
CrownEndBreak were re-applied by role. 0 rebuild errors; Top and Bottom follow the stock.

## 3. Draw force, energy and speed, before / after (simulated, `docs/fe/limb_crown/twin_compare.py` → `twin_compare.json`)

| Model | Peak hook force, N | Latched hook force, N | Stored energy, J | Bolt speed 154 / 250 / 400 gr, m/s | Crown / rear-holder reaction at full draw, N per limb | Crown preload at brace, N per limb |
|---|---|---|---|---|---|---|
| twin (rigid clamp at B, run_build p2_sized) | 317.6 | 314.9 | 14.554 | 48.47 / 39.94 / 32.36 | – | – |
| elastic root, today's crown | 312.6 | 310.1 | 14.633 | – | 571.8 / 497.6 | 176.4 |
| elastic root, rocker b3 | 315.0 (+0.76 %) | 312.4 | 14.631 (−0.01 %) | ×0.9999 (−0.007 %) | 556.0 / 481.3 | 177.0 (+0.3 %) |

The twin's draw force uses a rigid clamp, so its numbers (317.6 N, 14.55 J, 48.5 m/s at 154 gr) do not change with
the crown. The elastic-root option (draw_force RootOption, STR-08's model, on the same build) shows the crown's real
effect: under 1 % on force, nothing on energy or speed. Speed scales as √energy (same efficiency, `assumed`). The run
uses b3 (R 15 to 5.6°). The drawn crown (R 15 to 5.94°) differs only beyond 5.6° of slope, where the limb never goes
(at most 3.3°). **Root preload:** the apex height, and so the 0.35 mm crown squeeze, is unchanged. The brace crown
force goes 176.4 → 177.0 N per limb.

## 4. Cushion (pre-squeezed TPU, Gabriel 12-11)

**Overlap the CAD really has: 0.85 mm at rest, not DESIGN_LOCK's 0.50 mm.** The crown apex sits at n −2.150 (unchanged by
this task), so the 5.0 mm limb's tension face is at n +2.85 there. The LimbCushion flat is at n +2.000 (LIMB-ROOT's
read of the CAD, 12-11; not re-read here, and LimbCushion was not touched). Over the cushion's length the solved
overlap is 0.86–1.10 mm at full draw and 0.87–1.10 mm at the rear stop. 0.50 mm would need the cushion face at n +2.35.
That is Gabriel's geometry, so this task changes nothing there (idea below).

Modelled as preloaded: a TPU block (E 30 MPa, ν 0.45, `assumed` for 95A) over s 8.435–15.435, 7.5 mm thick to a held
seat, 5.0 mm wide, in contact with the limb's tension face, starting from the CAD overlap. Rocker b3:

| State | Compression face, % (no cushion → cushion) | Tension face, % | τ max, MPa | p max on the flat, MPa | Cushion force, N per limb |
|---|---|---|---|---|---|
| full draw | −0.751 → **−0.756** (+0.005) | 0.685 → 0.687 | 10.2 → 9.8 | 18.0 → 20.0 | **141** |
| rear stop | −0.777 → −0.780 (+0.003) | 0.711 → 0.713 | 9.9 → 10.2 | 18.0 → 19.9 | **142** |

The cushion changes no limb number by more than 0.02 points (largest +0.005), so the verdict stands with it: full
draw −0.756 %, margin 1.018. A stiffer TPU scales the change about linearly (+0.01 at 60 MPa), still under 0.02. The
TPU itself is compressed 0.86–1.10 mm out of 7.5 mm (11–15 %), at all times.

## 5. Fields

`data/fe_fields/limb_root/root_<state>.json` regenerated on the drawn crown (`ROOT_GEO = "b3_drawn"` in
`docs/fe/limb_root/export_fields.py`, same `px2.fe_field2d` v1 format, same grid). Each root file's `contact_strain`
block now carries this task's decomposition and a PASS / WARN verdict against 0.77 %. The tip files are unchanged: the
tip model does not see the crown, and its loads are the twin's. LIMB-ROOT-TWIN has not merged (no twin reader of
these files on main), so there is no twin display to check.

## 6. Decisions

1. **Rocker (option b), not a larger single radius (a) and not a pad (c).** The boss is 11.4 mm wide and the limb
   needs ≥ 2° of slope beyond its 3.2° rear-stop tangent. A single radius that keeps that slope is at most about R 60,
   which squeezes −0.81 %. The rocker puts a large radius only where the limb sits at full draw and keeps a smooth
   R 15 for the slope margin. A pad was not needed, and it would bring creep and wear that nobody has data on.
   Alternatives: widen the boss to take an R 200 (it changes the boss outline, which Gabriel's assembly would have to
   be checked against; not needed); a pad (above).
2. **Symmetric profile.** The limb only rolls forward, so a one-sided rocker would do. But Top and Bottom both derive
   unmirrored from one stock part, and a one-sided profile would face backwards on one of them unless each instance's
   orientation was proven. Symmetric is safe, and it fits.
3. **R 10 / R 140 junction at 2.0°, R 140 to 3.7°.** In round 1 the R 150 rocker's full-draw contact sat on its R 10 /
   R 150 junction (2.5°), and the curvature jump raised the pressure (19.2 MPa, −0.766 %). Moving the junction to 2.0°
   cleared it (16.1 MPa, −0.751 %). The R 140 must end before the room runs out for the R 15 that keeps the slope
   spare.
4. **Smooth-crown end = the end of the R 15 (5.6°, drawn 5.94°), not of the R 0.6.** The R 0.6 is an edge break. The
   R 15 is as smooth as the R 13–16 blend that LIMB-ROOT counted as crown. In round 2 the R 3 end arc was dropped,
   because it shrinks to about R 1 once it is made tangent to the CAD's real side lines (10° from the radial, not 20°
   from the face).
5. **Fillet2 deleted, the blend drawn in the sketch.** With tangent arcs into the side lines, Fillet2 has no edge.
   Keeping it would mean a sharp corner just to fillet it again. DESIGN_LOCK 6: edit the original sketch, don't stack
   a patch.
6. **Verdict value from LIMB-ROOT 5d's method on the base mesh, checked with a second mesh density.** The hand term
   on the FE pressure matched LIMB-ROOT's converged third mesh within 0.3 %. On the rocker the contact is 1.6 mm long
   (16 elements at 0.1 mm, against 5 on the old crown). The mesh ×2 run gives −0.7517 % by the method against −0.7507 %
   on the base mesh (+0.001 points), and the raw fine-mesh minimum alone is −0.7524 %. Method and FE agree, converged.
7. **b3_R140's E 40 rows from the first run are discarded.** Two batches solved the same deck at once and one read a
   part-written result (0.35 / 0.47 %). The E 40 verdict rows are the drawn batch's.
8. **The twin's draw-force numbers stay as they are.** It uses a rigid clamp, and the elastic-root comparison moves the
   force by under 1 %, so no twin parameter changes.

## Reproduce

```
python docs/fe/limb_crown/run_options.py options|b3|b3_sens|drawn [workers]   # local CalculiX, cached by deck hash in scratch/limb_root
python docs/fe/limb_crown/run_options.py collect                               # re-read every cached case into results.json (no solve)
python docs/fe/limb_crown/tables.py                                            # the tables above -> summary.json
python docs/fe/limb_crown/twin_compare.py rigid cad b3_R140                    # draw force / energy before-after (~3 min each)
PYTHONPATH=. python docs/fe/limb_root/export_fields.py root                    # data/fe_fields/limb_root/root_*.json on the drawn crown
```
