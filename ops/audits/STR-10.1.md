# Audit STR-10 #1 — REWORK

Branch `task/STR-10`, commit `92c40d4`, base `91afd8c`, audited 2026-12-01 by AUD-M2 on MSI.
Scratch: `C:\PX2work\run\AUD-M2.scratch\str10\`. Scripts there: `dump_default.py`, `rear_blend_z.py`, `record_loads.py`, `indep_root.py`, `extra_cases.py`, `tpu_diag.py`. Outputs: `study_rerun.json` / `.log`, `extra_cases.json` / `.log`, `compare_rerun.txt`, `refine_track.txt`, `tpu100w15.txt`, `indep_root.txt`, `rear_blend_z.txt`, `pytest_full.log`.
Commands below are run from the clone root `C:\PX2work\wt\AUD-M2` with `PYTHONPATH=.` and the task's interpreter.

The model is good. My own root solver uses a different method and reproduces the builder's contact points, rotation, lift and strain to 3–4 digits. The default is byte-identical to base, and the geometry matches CAD-09. 47 of the 51 study cases reproduce to 1e-8. The task goes back for four reasons:
- The committed results and doc were not produced by the committed code.
- The case the report calls non-convergent solves at E 40 and gives one of the two largest full-draw forces in the study.
- The bound the builder tells STR-03 to use (M3 head as a stop) was run at E 35 only. At E 40 it is 637.5 N.
- The convergence section describes a failure that is not the one that happens.

All four are fixed by a rerun and an honest rewrite of three tables and their text. No modelling change is needed.

## What it has to do (A.1, my words)

Written in `A_notes.md` before I read the report. The 5.0 mm GFRP limb is a lever through its holder, not a cantilever built in at s = 0.
- The tip load bends it toward −n.
- The CylLimbRetainer's R 100 crown, on the −n (compression) face, is the fulcrum. Apex s 15.343, face s 10.73–19.96, R 1 blends to s 9.77 / 20.91.
- The RearLimbHolder flat, on the +n face (s −56.3 to −43.0), takes the tail reaction.
- A TPU cushion with 0.50 mm intended preload, and an M3x6 head 0.50 mm off the straight face, sit on the +n face over the crown zone.
- The crown overlaps the straight limb by 0.35 mm, also intended preload.
- Contacts are one-sided and walk as the root rotates. The crown spans only ±2.6°, against an expected 4–5.5° of rotation, so the contact may reach the R 1 blend.
- The segment between the supports arches toward +n, toward the screw head.
- The tip is gripped over the last 20 mm: 212 free, 20 rigid, axle (10, 7.75–7.76).

All of this must be solved inside the whole mechanism at every draw position, at E 30 / 35 / 40, at full draw and at the rear stop. Every force and strain goes against 517 / 600 N and 1.0 %. Nothing is fixed here.

## Assumptions: mine vs the builder's

| Item | Mine (primary source) | Builder | Difference |
|---|---|---|---|
| Crown | R 100.0, apex s 15.3429 / n −2.150, blends R 1.0 to 9.7733 / 20.9126 (CAD-09 `limb_root`, `origin/task/CAD-09`) | same constants in `RootGeometry` | none |
| Rear holder | flat n +2.500, s −56.3..−43.0, then a blend. Sliced at 13 z levels: the profile is the same from z −3 to 14 within 0.01 mm (`rear_blend_z.txt`) | flat as CAD-09, blend = quartic through the z 4.3 slice | none; the 2D profile is fair across the width |
| Cushion | flat n +2.00, s 8.44..15.44 × w 5.0, **Ø6 counterbore open in it**, R 5 / R 6 fillets carry the rest | Winkler on flat + R 5 profile; counterbore listed under "not modelled" | stated, not modelled. Puts cushion stiffness in the middle where the hole is. Assumed range |
| M3 head | n +3.00, Ø5.5 at s 11.93 | same | none |
| Tip grip | CAD-09 `limb_tip_clamp`: grip a −20..0, axle a −10, m 7.75 | 212 / 20 / (10, 7.76) | 0.01 mm in m (pre-existing twin value), immaterial |
| Axial reaction | butt end (holder wraps it), not read | assumed at the butt | stated as assumed |
| Squeeze | 0.35 crown + 0.50 TPU = intended preload (Gabriel) | crown in every case, TPU only in the stiffness cases | consistent with the task's base case |
| Section, E | frozen preset, `scaled_25mm`, 20 mm | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The committed results JSON, tables 5 / 7 / 9 and the report do not come from the committed code.** The doc admits that table 7 "was run before the damping". Four cases differ on a rerun. **(a) TPU 100 MPa × 15 mm is reported as "does not converge (no full-draw solution)", at both E.** With the committed code, E 40 solves cleanly: 632.0 N at full draw (32 N over the 600 N overload), 1.056 / 1.066 % strain, rear stop 737.1 N and 1.123 / 1.134 %, W−ΔU −1.73 mJ. That is one of the two largest full-draw forces in the study (screw stop at E 40, finding 2, is 637.5 N). It is missing from table 9 and from the recommendation to STR-03. That recommendation's "upper bound" (100 × 5 and 50 × 15) is the largest cushion that happened to converge in the stale run, not the top of the builder's own assumed range. **(b) At E 35 the same case lands on a different brace.** Brace x −37.42 against −38.01 at E 40, the sweep starts at 23.5 mm, and full draw is at 146.22 mm against 145.64. W−ΔU is **+103.8 mJ**, ten times STR-01's 10 mJ, so it is not a valid result. The cause is physical and should be reported: as the cushion stiffens, the rear holder unloads at brace. Rear reaction at brace per limb: 65.7 (no cushion), 49.8 (50 × 5), 36.1 (100 × 5), 24.0 (50 × 15), 2.2 / 1.5 N (100 × 15). The butt is barely held, and the brace state is near a contact change. **(c) The refine-4 rows changed**: 195 → 281 points, W−ΔU −3997 → −680 mJ; `root_refine4`: 239 → 147 points. Required: rerun the study and the tables with the committed code. Report 100 × 15 (E 40 as a result; E 35 fixed, or marked invalid with the reason). Put it in table 9 and in the "which model governs" paragraph. Mention the rear holder unloading at brace with a stiff cushion. | Committed vs rerun: `compare_rerun.txt`. Every other case matches to ≤1e-8 relative. 100 × 15: `tpu100w15.txt`. Rear reaction at brace against cushion stiffness: `study_rerun.json` key `brace.rear_R_N_per_limb`, and `tpu_diag.txt`. All simulated; TPU modulus assumed. | `python -m px2_twin.sims.string_opt.root_study --out <scratch>\study_rerun.json --workers 4`, then compare with `docs/strings/root_model_results.json` (`compare_rerun.txt` has the script output). 13 min on MSI. |
| 2 | **The screw-stop bound, which the report tells STR-03 to use "for the head as drawn", was run at E 35 only.** Acceptance 3 and 4 ask for E 30 / 35 / 40 and for every value above a limit. At E 40 this case gives the largest full-draw force of the study, and it is not listed: **637.5 N** at full draw (37.5 N over 600), 1.067 / 1.077 %, rear stop **746.8 N** and 1.140 / 1.151 %, head reaction 2156 N per limb. At E 30: 478.1 N, rear stop 560.1 N. The headline "+41 N with the head as a stop at E 35" is +46.6 N over the rigid clamp at E 40. Screw stop plus TPU 50 × 5 changes the force by 0.1 N (557.9 / 637.6), so the screw stop alone is a fair bound. Required: run it at E 30 and E 40, list it in tables 5 and 9, and state the E 40 numbers in the recommendation. | Simulated, E assumed, with the builder's `run_case`: `extra_cases.log` | `python C:\PX2work\run\AUD-M2.scratch\str10\extra_cases.py <out.json>` |
| 3 | **The convergence text describes the wrong failure, and table 7 prints non-results as results.** The report says that at 0.1 / 0.5 "281 of 288 points" converge and "the other 7 stop at fsolve's 1e-5 residual test". In fact the refine-4 sweep **misses the first 49.4 mm of draw**: it starts at 51.5 mm, with steps halved to 0.062 mm at its start. `root_refine4` starts at 95.0 mm. That is why W−ΔU is −680 mJ. The refine-8 row (514.33 N, 20.168 J, 0.9755 %) comes from a 3-point sweep whose "full draw" is at 145.99 mm instead of 145.61. It is not a result, but it sits in table 7 next to the others. In value the model is converged: where refine 4 has points, force differs from the default mesh by ≤ 2.5e-3 N, root rotation by ≤ 2e-5° and lift by ≤ 6e-5 mm. Refine 2 differs by ≤ 2.5e-5 N over all 295 points. Required: describe the refine-4 sweep as it is (interval computed, pointwise agreement). Mark refine 8 as failed. Show the W = ΔU closure on the computed interval or say it was not computed. No tolerance needs to change. | `refine_track.txt` (draw range, gaps, pointwise differences) | the rerun of finding 1, then the comparison script whose output is in `refine_track.txt` |
| 4 | **The source cited for the rear-holder blend is not in the commit.** `root.py` line 53 says `docs/strings/root_geometry.py` prints `REAR_HOLDER_MESH_SN`. No such file exists on the branch or in history. The points are right (my slice at z 4.3 gives 2.549 at s −41.0 and 2.593 at −40.0; theirs 2.521 at −41.55, 2.554 at −40.90), but the provenance chain is broken. Required: commit the script or cite one that exists. | `ls docs/strings/root_geometry.py`: not found | `python C:\PX2work\run\AUD-M2.scratch\str10\rear_blend_z.py` |

## Checked and fine

- **Default unchanged.** `SIM.run` on `frozen_2026_11_29` and `cad_baseline`, plus `solve_at_string_x` probes: SHA-256 of the full output dump is identical at base `91afd8c` and at HEAD (`78b60b74…`, `05d4f5e4…`, `6d9695b0…`). 517.012 N, 19.762 J, 1.0004 %. `python dump_default.py`, run once with the base tree from `git archive` and once with HEAD.
- **Gaming (F).** The diff changes no test, threshold, check, tolerance band or preset. `data/` is untouched. `sim.py` only adds plumbing for the options; the fsolve settings are unchanged.
- **Root model, independent check.** `indep_root.py` is my own solver: exact face offset, statics integrated on a 0.005 mm grid, contacts by tangency, Picard iteration on P-δ. Fed the junction loads recorded from the builder's whole-mechanism run, at E 35 it gives:

  | | Contact s | Section s | Rotation | Lift | Strain |
  |---|---|---|---|---|---|
  | Full draw, mine | 19.989 | 20.182 | 4.410° | 0.8622 mm | 0.9715 % |
  | Full draw, builder | 19.989 | 20.180 | 4.410° | 0.8623 mm | 0.9715 % |
  | Rear stop, mine | 19.995 | – | 4.734° | 0.9089 mm | 1.0387 % |
  | Brace, mine | 15.868 | – | 0.301° | 0.3714 mm | – |

  Rear stop and brace agree with the builder in the same way. My retainer forces are 458.4 / 423.0 N per limb against 457.0 / 422.6. The builder reports the n-component; the normal force is 0.3 % higher. Immaterial, but the line load is n-component / 20 mm. With the tangential force component included: rotation 4.401°, lift 0.8605 mm.
- **Hand check (assumed).** Rotation 4.41° over a 61 mm span gives M ≈ 25.3 kN·mm per limb, a rear reaction ≈ 415 N and an arch rise in the screw zone ≈ 0.4–0.63 mm plus the chord. All consistent.
- **Physics of the result.** A concave segment between the supports puts the rear contact at the front end of the rear flat, on its blend, and arches the limb toward +n under the head. The crown spans 2.6°, so the contact goes onto the R 1 blend from about 110 mm of draw. This is what the twin shows, and it matches my A.
- **Reproduction (C).** 47 of 51 cases match the committed JSON to ≤1e-8 relative: tables 1–4, 6 and 8, and the TPU 25 / 50 / 100 × 5 and 50 × 15 rows. Every non-limit table row the generator prints is verbatim in the doc. Table 9 in the doc is a stated subset of the generator's list.
- **Energy.** W−ΔU is −0.63 to −1.73 mJ in every valid case against STR-01's 10 mJ. Without the geometric stiffness it is +37.8 mJ, as reported.
- **Convergence in value.** Elastica steps ×2 / ×4, draw step ½ and penalty ×10 are unchanged at the printed digits. For the mesh, see finding 3.
- **Geometry sensitivity.** ±1 mm on each support, squeeze 0 / 0.70, crown R 85 / 105 / flat, blend R 0.5 / 2.0: all rerun and matching. STR-05's estimates are set against the simulation, and the differences are explained.
- **Rear stop** (STR-09 merged into base): done.
- **Left / right:** done.
- **Tip asymmetry:** the ±0.26° bound is reasonable. The interference case is labelled assumed.
- **Provenance (H).** Simulated, with E, the TPU and the axial reaction labelled `assumed`. Geometry is quoted as "CAD-09 in rework". Nothing is called measured or validated.
- **Requests** `CORE-1796112189` and `BAL-1796112195` exist on main. All commits are authored and committed by `px2-winder@users.noreply.github.com`.
- **Tests.** `python -m pytest -q px2_twin/sims/draw_force`: 7 passed in 69 s. Full suite: see the last line.

## Out of scope, does not change the verdict

- **Contact on the R 1.0 front blend (STR-08).** My Hertz line-contact estimate, `assumed`: 26.9 N/mm (E 40, rear stop) on R 1.0, with E* about 10.5 GPa (GFRP transverse modulus about 11 GPa assumed, 6061 at 69 GPa). That gives a half-width of about 0.06 mm and p0 about 300 MPa, likely above the through-thickness compressive strength of a pultruded strip. This is the knife-edge case of NORTH_STAR §7 in a new place. The builder flagged it for STR-08; it should be at the top of STR-08's list.
- **M3 head.** Every cushion case still lifts the limb past the head as drawn: 0.55–0.82 mm against a 0.50 mm gap. Only the screw-stop case is geometrically consistent with the CAD as drawn, and it puts 1.6–2.2 kN per limb on an M3 head seated on TPU. Already with CAD and STR-08 per Gabriel's answer.
- **Brace with a stiff cushion.** The rear holder carries almost nothing (finding 1b), so the limb's position at brace is set by the cushion-to-crown pinch alone. Worth STR-08 sizing the cushion with that in mind.
- **Cushion counterbore.** The Winkler on the flat puts stiffness where the Ø6 counterbore is. With an assumed modulus × width this is a range, not a defect; the builder states it.

## Not checked, and why

- **SolidWorks.** Not opened. The CAD-09 values were taken from `origin/task/CAD-09:data/cad_snapshots/2026-12-01_asbuilt_2.json` (`limb_root`, `limb_tip_clamp`) and from the export mesh. CAD-09 is in rework, so a later correction there could move the values listed in the doc's "what would move" section.
- **The free elastica / mechanism coupling** (pre-existing STR-01 code). I checked it only through energy closure and the junction loads, not term by term.
- **Right side.** Only the clamp y changes. The mirror plane of A. Riser was not read. The upper limbs were not modelled separately.
- **TPU modulus realism.** A pocketed, confined 95A pad may be stiffer than 100 MPa effective. I did not evaluate this beyond the builder's range and the 200 × 15 diagnostic in `tpu_diag.txt` (root solve only).
- **The E 35 brace of TPU 100 × 15.** I did not establish which brace branch is physical. I only showed that the result fails W = ΔU.
- **The refine-8 failure.** Not investigated beyond the JSON. Likely conditioning: the stiffness matrix at h 0.05 over 80 mm. Not shown.
- **BAL-01.1 script A.** Not rerun; I used CAD-09 `limb_tip_clamp` instead.
- **Not modelled by the builder, and not required:** friction at the contacts, the latched position, and 3D effects (the crown's far sharp edge 0.1 mm inside the limb flat).
- **Line endings and formatting** of the 205k-line JSON: not inspected.

Tests: `python -m pytest -q -p no:cacheprovider` at `92c40d4` on MSI: exit 0, 307 pass marks, no failure or error mark, 1 warning (starlette deprecation), 22.5 min (`pytest_full.log`). As in the builder's log, pytest printed no "N passed" summary line under -q; the exit code and the marks are the evidence.
