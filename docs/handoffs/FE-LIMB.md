# FE-LIMB: strain along the four 30 x 5 glass/epoxy limbs at brace, latched, shot peak and dry fire

Frame B, mm, N, MPa, %. Twin build `p2_pick` (cam D, 30 x 5 stadium limbs, two per cam, E 35 GPa `assumed`), mesh
set px2_2026-12-04. Every strain is `simulated` on `assumed` inputs (limb E, string EA, masses); nothing is measured.
No CAD was changed.

## Plain summary (for Gabriel)

- The twin now shows the strain along each of the four limbs, at every phase, instead of one number. The strain is
  highest at the root, right where the limb leaves its clamp, and falls off steadily to about a sixth of that at the
  tip grip. All four limbs carry the same field (the two cams are mirror images, the upper and lower limbs bend alike).
- **Latched (string on the nut) governs: 0.764 % at the clamp edge, against your 0.77 % life limit (u 0.992, margin
  1.008).** That is the number the twin's `limb_strain` check already shows; the field confirms it and shows where it
  sits. At E 40 GPa the strain is the same (it depends only on the shape the limbs take); the fibre stress is higher
  (306 instead of 267 MPa), and so is the allowable stress at that E.
- At brace (strung, at rest) 0.197 %. In a 154 gr shot, at the peak load of the string stop, 0.178 %; in a dry fire
  at its peak, 0.158 %. Both peaks happen just past brace, where the limbs have relaxed a little. Even if the whole
  dynamic push of the stop went straight down the limbs (an upper bound), they stay under 0.20 % (u 0.25).
- A 3D CalculiX model of one limb, loaded with the same end force, bends to the same tip position within 0.2 % and
  the same surface strain within 2 % over most of the length; near the clamp the 3D model reads 2-5 % lower than the
  beam, so the twin's numbers are on the safe side there.
- Not modelled, and greyed out (magenta) in the twin: the root inside its holder (clamp edge contact and the R40
  retainer crown) and the tip inside the LimbClamp.

## 1. The limb states, from the sims (never re-derived)

| phase | where it comes from | end force per cam (Fx, Fy) N | tip angle |
|---|---|---|---|
| brace | draw_force brace, `run_build("p2_pick")` | (-58.5, -88.2) | 10.23 deg |
| latched E35 | draw_force probe at the latched string x -183.135 on the nut seat (the twin's own call, `px2_twin/twin/build.py`) | (-593.9, -313.1) | -5.10 deg |
| latched E40 | same call, E 40 GPa | (-678.8, -357.8) | -5.10 deg |
| shot peak 154 gr | shot_dynamics 154 gr re-run on the twin's family (`model.simulate`, same call as `sim.rerun_shot`): clamp stop peak 1449.7 N at 7.64 ms (= the twin row), bow beta -2.660 mm (the nock is 4.17 mm past brace); limb on DRY-PAST's solved past-brace pose at beta -2.660 | (-63.5, -82.6) | 10.68 deg |
| dry fire | DRY-PAST case (a) peak (twin knob), beta -5.66, solved past-brace pose | (-57.4, -73.7) | 11.19 deg |

Each state is re-shot with draw_force's own elastica (`shot_dynamics.past_brace._shooter`: rigid clamp at
(-286.43, 72.74) at 15 deg, free length 182, axle at (40, 7.76) on the rigid tip grip): the end force and clamp
moment that put the axle and tip angle where the sim has them. Axle within 4e-14 mm; end force equal to the sim's
(Fx, Fy) within 3e-8 % (brace, latched, E40); peak strain equal to the sim's `strain_total_pct` (0.76395 %).
Surface strain per limb: eps(s, eta) = -kappa(s) eta + N(s)/EA, kappa = M/EI, both fibres (eta = +-2.5).
Results: `docs/fe/limb/fe_limb_results.json` (states, per-station profile, field arrays).

## 2. Peak strain per phase against the 0.77 % life limit (rows.json `limb_strain`)

| phase | peak surface strain | fibre stress | where | u = eps / 0.77 % | margin | two-density (RK steps x2) |
|---|---|---|---|---|---|---|
| **latched E35** | **0.7640 %** (bending 0.7575, membrane -0.0065) | 267.4 MPa | clamp edge s = 0, compression face | **0.992** | **1.008** | -6e-7 % |
| latched E40 | 0.7640 % | 305.6 MPa | same | 0.992 | 1.008 | (same shape) |
| brace | 0.1966 % | 68.8 MPa | s = 0 | 0.255 | 3.92 | -2e-6 % |
| shot peak 154 gr | 0.1783 % | 62.4 MPa | s = 0 | 0.232 | 4.32 | -1e-6 % |
| dry fire (EA 300) | 0.1576 % | 55.2 MPa | s = 0 | 0.205 | 4.89 | -1e-6 % |

Along the limb, latched (tension / compression face): s 0: 0.751 / -0.764; 20: 0.710 / -0.722; 45: 0.646 / -0.658;
91: 0.496 / -0.508; 136: 0.320 / -0.331; 182 (tip grip): 0.120 / -0.131 %.

**Against `limb_strain`:** the twin row is draw_force's `strain_total_pct` at the latched x on the nut seat, 0.7640 %:
the field's peak is the same number (identity, not a new value). STR-03's holders give 0.7665 % (summary latched);
STR-08's rear-stop 0.7834 % (cocking, accepted by Gabriel 12-05) is not a phase of this task. In the shot the twin's
timeline holds the brace value past brace (0.196 %); on DRY-PAST's solved past-brace poses the shot and dry-fire
peaks are 0.178 / 0.158 %: lower, the limbs relax past brace.

**Linear between phases? No.** From brace to latched the end force grows x6.3 (106 -> 671 N) and the strain x3.9;
the tip turns 15 deg. Every field is baked per state (`scaling.mode` `none`).

**Dynamic stop (not in the 1-DOF shot model).** The shot model keeps the limb on its static shape (BAL-03); the clamp
load at the stop peak (1450 N for 154 gr, 1859 N twin dry fire, 3510 / 3789 N DRY-PAST (a)/(b)) is not in static
equilibrium with any nearby pose (a static elastica under it puts the axle 100+ mm away). The limb's bending mode with
the tip mass (tens of Hz) is far slower than the ~0.2 ms stop, so the bending stays the shape's; the stiff axial path
passes the load to the root. Upper bound, whole clamp load as limb compression (EA two limbs 1.012e7 N): +0.014 % (shot: 0.193 %, u 0.250),
+0.018 / +0.035 / +0.037 % (dry fire): **at most 0.195 % (u 0.253)**.

## 3. CalculiX check (latched E35, the governing case)

Straight 30 x 5 bar (root 20 mm held on every face, free 182, grip 40), E scaled to 32.60 GPa so that EI equals the
stadium's (291.1 mm^4 per limb), nu 0.28, NLGEOM, C3D10; the end force per limb (-327.4, -74.3) N applied as two
parallel forces on the grip at s 190 / 214 whose resultant passes through the axle (rigid grip). Winder.

| | h 2.5 (`206bca881de5c3aa`, 24k nodes) | h 1.5 (`6d71d63ed6c1a12f`, 1.74 GB) |
|---|---|---|
| free-end deflection vs beam | 0.05 % | 0.16 % |
| free-end angle (beam -5.101 deg) | -5.099 deg | -5.144 deg |
| reaction / applied | 100.000 % (eq err 3e-5 %) | 100.000 % |
| surface fibre strain vs beam, s 40-150 (from FE displacements) | -1.8 .. -0.4 % | -1.9 .. -0.4 % |
| same, s 5-20 | -5.4 .. +1.0 % (FE lower: beam conservative) | -5.4 .. +1.2 % |
| change h 2.5 -> 1.5 at every station | | < 0.3 % |

The tip load is the sim's to the newton by construction and the deflection matches within 0.16 % (acceptance 3 %).
Near the held face the 3D bar reads lower than the beam (the clamp restrains anticlastic bending of the 30 mm wide
plate; decays over ~40 mm); the vm there (246-265 MPa within 2-9 mm of the held face, growing with refinement) is a
support singularity: `not_converged`, not quoted.

## 4. Twin fields

`data/fe_fields/manifest.d/FE-LIMB.json`: five studies (latched_E35, latched_E40, shot_peak_154gr_E35,
dry_fire_EA300_E35, brace_E35), each on `25mm Limb#1` with mirror_parts #2 (mirror_z 23.4), #3 (mirror_y),
#4 (mirror_y, mirror_z 23.4): 20 fields, v1.1, `display_mesh` false. `allowable_MPa` = 0.77 % x E (269.5 MPa at E 35,
308.0 at E 40), `allowable_name` names both; `u` = strain / 0.77 %. brace has no case_group (shown on demand, never
auto-picked over latched).

- **Beam field** (`tools/fe/beam.py`, new; `export_all` routes an entry with `beam_field` to it): each twin vertex is
  placed on the beam by arc length and fibre offset along draw_force's full-draw centreline (the export pose sits on it
  within 0.65 mm, re-centred on the part's own mid-surface), value |eps| E. Check per part: 192 top/bottom-face
  vertices within 0.29 % of the beam's outer fibre (max), |eta| <= 2.507 mm on every unmasked vertex; the highest
  unmasked vertex sits at the clamp section (267.4 MPa vs the beam's 267.4). Mirrors checked by placing each part's
  own vertices (y flipped for #3, #4).
- `fe_key` = content hash of the committed state (`beam_key`); export refuses a stale registration. `export-all` from
  the committed results: second run 0 exported, 49 skipped.
- Format, additive (backward compatible): `strain_pct_per_MPa` (100 / E, to show % in the viewer), `field_kind: "beam"`.
- `not_converged` (masked, magenta): root s < 0 inside the holder (clamp-edge contact and R40 retainer crown; the
  sim's rigid clamp; STR-10 two-support root gives 0.742 % for the 0.770 % rigid sizing, STR-03) and the tip grip
  s > 182 inside the LimbClamp. No threads or sharp inside corners on the limb.

## 5. Sensitivity (each once)

| input | change | effect on the latched peak |
|---|---|---|
| limb E 35 -> 40 GPa | | strain 0.0 % (geometry-only); stress +14.3 % with its allowable |
| elastica RK steps x2 | | -6e-7 %: negligible, checked |
| root model rigid -> STR-10 two-support | (STR-03, not re-run) | -3.6 % (0.742 vs 0.770 on the sizing) |
| twin pose vs beam centreline | 0.65 mm offset, re-centred | field values 0.29 % |
| shot-peak beta: nock draw -4.17 used as beta (first attempt) -> bow beta -2.660 (shot re-run) | 1.5 mm | shot 0.168 -> 0.178 % (+6 %, adopted); brace pose 0.197 % (u 0.26) |
| dynamic stop, axial bound | +0.014 .. +0.037 % | shot/dry fire <= 0.195 % |

Within 10 % of a limit: only latched (u 0.992), exactly the number the design was sized to (STR-03, DESIGN_LOCK 2).

## 6. Files

- `docs/fe/limb/fe_limb.py` (states, CalculiX check, registration), `docs/fe/limb/fe_limb_results.json`.
- `tools/fe/beam.py` (new), `tools/fe/twin.py` (`export_all`: 5 lines for `beam_field` entries).
- `data/fe_fields/manifest.d/FE-LIMB.json`; `data/fe_fields/25mm_Limb*/` (20 fields).
- `tests/test_fe_limb.py`.

## Decisions

1. **Beam field checked against CalculiX, not a CalculiX field.** The twin's limb mesh is in the drawn (full-draw)
   pose, bent, while the limb is straight when unloaded: a 3D solve on that mesh would start stress-free bent. The
   alternative, a straight CalculiX bar per phase mapped by material coordinate, adds four NLGEOM solves for a field
   the beam already gives within 2 % (and conservatively near the root). The spec allows it; the check is at the
   governing case.
2. **States re-shot from the sims' poses** (axle and tip angle) with draw_force's own shooter, so brace/latched match
   draw_force exactly and the past-brace phases use DRY-PAST's audited poses; no new limb model.
3. **Shot peak and dry fire on the solved past-brace pose**, not the twin timeline's held brace value (the timeline
   says past-brace values are held at brace: a placeholder). The bending is the shape's (1-DOF model); the dynamic
   push is bounded separately (section 2). Alternative (static elastica under the dynamic clamp load) rejected: no
   equilibrium near the real pose.
   The shot's pose is the bow's beta at the clamp peak, read from shot_dynamics' own 154 gr re-run
   (`ShotResult.stop_peaks_beta_mm["clamp"]`, -2.660 mm), not the row's `stop_peaks_draw_mm` (-4.17 mm, the nock's
   draw, which the first attempt used as a stand-in: 0.168 %, 6 % low; audit FE-LIMB #1). The re-run reproduces the
   twin row's clamp peak exactly (1449.7058 N), so it is the same shot.
4. **Fibre stress in the `vm` slot**, allowable 0.77 % x E, so `u` reads directly as strain / life strain and the viewer
   needs no change; `strain_pct_per_MPa` added for a % readout. Alternative (a strain-valued file) would need viewer
   work for no new information.
5. **brace without a case_group**: the twin's phases are latched / shot_peak / dry_fire; a brace field in "latched"
   would be auto-picked ahead of the latched one.
6. **Root and grip masked**, the clamp-section nominal strain quoted: it is the sizing quantity of `limb_strain` and
   DESIGN_LOCK 2; the clamp-edge contact peak needs a clamp model (idea below), not a beam.
7. **Merge failure 12-09 (two browser tests): load, not the limb fields; nothing changed in the fields or tests.**
   Measured on this branch after merging main (ed23d877), one run each, back to back, same PC state:
   - `test_fe_tex` self-test page, limb fields present: 279.3 s, `pass` true, no false key, 8c `sample_step_ratio`
     1.097 (limit 1.15), `fe_live.fallback_ok` true. Limb folders moved aside: 252.5 s, ratio 1.099, all true.
     Coordinator's main-only run under load: about 360 s, ratio 1.095. All well inside the 600 s wait.
   - The limb fields are drawn on the twin vertices (`display_mesh` false, 966 vertices, about 1.9 kB per file,
     336 kB for all four limbs), so they add no display mesh to the FE-on/off ratio.
   - `/api/fe_fields/scale` (`compute_fe_scales`, warm timeline): 182-230 ms for 49 fields, of which the 20 limb
     fields take 23 ms. They do not threaten the page's 2 s fallback wait.
   - The failing local run (656 s page) had a cold twin cache (553 s fixture setup) with my own timeline warm-up
     running alongside; `test_perf` passed in that same run (619 s, every assertion).
   Alternative (dropping the latched_E40 fields to save about 5 s of page time) rejected: it removes data for
   noise-sized gains.
