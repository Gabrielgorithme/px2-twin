# STR-10 Two-support limb root in draw_force: the CAD's root next to the rigid clamp
Branch `task/STR-10`, WINDER, 2026-12-01; commit count in the submit line of the helper.

All results are `simulated`. E is `assumed` (30 / 35 / 40 GPa). TPU modulus and effective width are `assumed`, and so is the axial reaction at the butt. The root geometry is nominal CAD geometry: CAD-09 values, "geometry read from the CAD, CAD-09 in rework". The rear-holder blend is read from export 2026-11-30_v1. Nothing is measured or validated.

## Result
- **draw_force gains two options; the default is unchanged.**
  - `SIM.run_with(design, cad, root=RootOption(), tip=TipGrip())` → (out, checks, probes, extras). Code: `px2_twin/sims/draw_force/root.py`.
  - Two-support root: the limb is a linear beam-column from its butt (s −58) to s 22, with one-sided point contacts on the RearLimbHolder (tension face) and on the CylLimbRetainer crown R 100 with its R 1 blends (compression face). Optional: TPU cushion as a preloaded Winkler foundation, and the M3 head as a stop.
  - The whole mechanism is solved at every draw position, as before.
  - Tip grip: 212 free / 20 rigid / axle (10, 7.76).
- **Study:** `px2_twin/sims/string_opt/root_study.py` (51 cases) → `docs/strings/root_model_results.json`. Tables by `root_tables.py`. Write-up: `docs/strings/root_model.md`.

| E 35, full draw (E 30 / E 40) | Rigid clamp | Root + tip grip | Root + tip, TPU 50 MPa × 5 mm | Root + tip, M3 head as a stop |
|---|---|---|---|---|
| Peak force at the nut, N | 517.0 (443.2 / 590.9) | 510.5 (437.6 / 583.5) | 520.9 (– / 594.0) | 557.8 |
| Stored energy, J | 19.76 | 19.98 | 20.52 | 21.23 |
| Fill factor | 0.2625 | 0.2687 | 0.2705 | 0.2614 |
| Peak strain, bending / + membrane, % | 1.000 / 1.010 | 0.972 / 0.981 | 0.992 / 1.001 | 1.067 / 1.077 |
| Peak-strain section | s 0 (clamp) | s 20.2, the section on the retainer's R1 front blend | same | s 19.3 |
| Retainer contact on the part, s | – | 15.87 brace → 19.96 at 110 mm draw → 19.99 full → 20.00 rear stop | 19.98 | 19.26 |
| Root rotation at full draw / rear stop | – | 4.41° / 4.73° | 3.98° | 2.24° |
| Reactions per limb, rear / retainer | – | 423 / 457 N | – | screw head 1887 N |
| Lift under the M3 head (gap 0.50 as drawn) | – | 0.862 mm (−0.36) | 0.788 mm | 0.502 mm (stop) |
| Rear stop: force at the nut, N | 611.3 (523.9 / 698.6) | 599.6 (513.9 / 685.2) | 610.7 | 653.5 |
| Brace Tp / Ts, N | 18.7 / 25.0 | 21.3 / 28.5 | | |
| W on hook − ΔU, mJ | −0.45 | −1.34 | −1.39 | −1.33 |

Findings:
- **The root as modelled barely changes the bow** (−1.3 % force, +1.1 % energy, −0.03 % strain). Three effects nearly cancel: a shorter free span, the root rotation, and the 0.34° tilt from the 0.35 mm crown squeeze.
- **What it does show is where the limb bears.**
  - The contact walks off the R 100 crown at about 110 mm of draw.
  - It bears on the R 1.0 front blend for the last 35 mm of draw and at the rear stop, at a line load of 23 N/mm at E 35 (26–27 at E 40).
  - The peak strain sits there, inside the holder.
- **The limb lifts 0.86 mm under an M3 head that is 0.50 mm away as drawn.** The base case (cushion carries nothing, head ignored) is therefore not physical for the CAD as drawn. With the cushion preloaded as Gabriel intends, or with the head reached, the force at the nut rises above the rigid clamp's: +4 to +21 N, and +41 N for the head as a stop at E 35.
- **Noticed and stated, not fixed:**
  - the M3 head interference (STR-08; the CAD lane is changing the screw per Gabriel's answer);
  - the R 1 front blend as the load-bearing surface (STR-08);
  - the rear contact on the holder's blend, 2 mm past its flat.

## Acceptance
- **Root option; default stays the rigid clamp, bit-identical to STR-01; frozen presets untouched; parameter until CORE: PASS.**
  - JSON dumps of the whole output for `frozen_2026_11_29` and `cad_baseline` were taken before any change. They are byte-identical after it, with `run()` and with `run_with()` without options.
  - `test_root.py::test_default_is_unchanged` also checks STR-01's committed `baseline_metrics.json` at E 35.
  - No preset or DesignSpec change. Request `CORE-1796112189` (as CORE-08 for STR-06).
  - Commands: `python -m pytest -q px2_twin/sims/draw_force`; byte check: script `C:\PX2work\run\STR.scratch\s10\bitid.py`, golden files in the same folder.
- **Two-support root as the CAD has it: PASS.**
  - Each value's source is in `docs/strings/root_model.md` §1. Contact is one-sided and walks (table 3).
  - Bearing points: at brace, retainer s 15.87 and rear s −42.48; at full draw, 19.99 and −40.89; at the rear stop, 20.00 and −40.63.
  - TPU carries nothing in the base case; the stiffness cases are table 5 (E_TPU 25 / 50 / 100 MPa, width 5 / 15 mm).
  - Whole mechanism solved at every position.
  - The CAD limb as drawn (curved from s 0, 0.47–1.01 mm through the crown) is stated, not used.
  - SUP 02:05 replacement values: crown R 100 with apex, blends R 1.0, contact against rotation and whether it reaches the blend: yes, from about 110 mm of draw. The auditor's R ≤ 60 for 5° is confirmed: the crown spans 2.6°. STR-05's 15–22 N/mm is set against 19.6–26.9 N/mm simulated.
  - SUP 05:00: CAD-09 values are the nominal, and both sides were run.
  - New output: lift-off toward +n over s 9.18–14.68 at full draw (0.862 mm) and at the rear stop (0.909 mm), against the head's 0.50 / 0.15 mm.
  - Command: `python -m px2_twin.sims.string_opt.root_study`, then `python -m px2_twin.sims.string_opt.root_tables`.
- **Against the rigid clamp at E 30 / 35 / 40, full draw and rear stop, every listed quantity; STR-05's hand estimates compared: PASS.** Tables 1 and 2 hold:
  - force, energy, fill factor;
  - strain, bending only and with the membrane term;
  - peak section, strain in the holder;
  - both reactions and the line load;
  - root rotation, brace Tp / Ts, cam rotation.

  The STR-05 comparison table is in root_model.md §2. Disagreements: span 60.9 mm, the short end of STR-05's 60–78, because the rear contact is on the holder's blend; the retainer reaction is 11 N above STR-05's range because it carries the end shear; the contact is at 19.99, not 20.7.
- **Every value above a limit listed; nothing changed; which model the pick is judged on: PASS.**
  - Table 9 in root_model.md; full list from `root_tables`.
  - Recommendation (root_model.md §2): STR-03 takes the larger of the rigid clamp and root + tip with the cushion stiff (50 × 5 nominal; 100 × 5 and 50 × 15 upper). That is the root model on the frozen build. For the head as drawn, it also takes the screw-stop bound.
- **Geometry not CAD-confirmed: ±1 mm on each support, squeeze, crown R 85 / 100 / 105 / flat, blend R, and the list of what moves: PASS.**
  - Table 6 and root_model.md §2 "What would move if CAD-09 corrects a value".
  - The 14.90° limb-axis case is dropped, as SUP 02:05 says.
  - ±1 mm was applied along s. The n position is covered by the squeeze cases (crown overlap 0 / 0.35 / 0.70).
- **Convergence: beam discretisation halved twice, results hold; W = ΔU with the root on: PASS on values, with one limitation.**
  - Root mesh 0.4/2.0 → 0.2/1.0 → 0.1/0.5: brace, full draw and rear stop are identical to every printed digit.
  - At 0.1/0.5 the sweep converges at 281 of 288 points in the last run (with the contact damping; the committed study table, run before the damping, shows fewer). The other 7 stop at fsolve's 1e-5 residual test, so W − ΔU is shown at 0.4 and 0.2 only (−1.34 mJ both, against STR-01's 10 mJ). The tolerance was not touched.
  - Elastica steps ×2 and ×4, draw step ½ and penalty ×10 are unchanged.
  - Table 7. Command: `python -m px2_twin.sims.string_opt.root_study --only root+tip_refine,root+tip_E35`.
- **Provenance and tests: PASS.**
  - Labels as above.
  - `python -m pytest -q -p no:cacheprovider`, full suite once on the final code: exit code 0, 307 pass marks, no failure mark, about 30 min on Winder (log: C:/PX2work/run/STR.scratch/s10/pytest_full.log).
  - 5 new tests: default unchanged, geometry against CAD-09, statics and E-scaling, a known two-support beam answer, whole-mechanism energy.
- **SUP 02:25 tip grip: PASS.**
  - BAL-01.1 script A reproduced: clamp parts at 30.00–50.00 mm.
  - The `TipGrip` option gives 514.8 N, 0.996 %, 19.69 J, as the auditor's scratch run did.
  - Reported at E 30 / 35 / 40, alone and with the root.
  - Request `BAL-1796112195` names the split (212 / 20; 190 free with the root option).
- **SUP 05:00 and 06:55 (CAD-09 keys, tip grip as the boundary): PASS.**
  - The tip boundary is the LimbClamp grip (rigid over the last 20 mm).
  - The M3 numbers are set against the lift.
- **SUP 07:15 tip asymmetry: PASS.** Paragraph in root_model.md §2 item 8. A ±0.26° bound changes the force by ±0.09 N and the strain by ±0.0003 % (simulated). The interference case is assumed to equal the rigid grip.
- **Gabriel: squeeze as intended preload: PASS.** The 0.35 mm crown squeeze is in every root case; the 0.50 mm TPU preload is in the stiffness cases.

## Assumptions
- E 30 / 35 / 40 GPa: assumed (twin default).
- The limb is straight and unstressed when unloaded (as in the rigid model).
- Linear beam-column in the root segment (rotations ≤ 5°), with the second-order axial shortening and geometric stiffness.
- Axial reaction at the butt: assumed.
- Frictionless rigid contacts with a penalty k = EI × 1 /mm (×10 gives no change).
- TPU 95A: E 25–100 MPa, effective width 5–15 mm, thickness 7.5 mm, Winkler on the flat + R5 profile: all assumed.
- Rear-holder blend profile: a quartic fit to the CAD-01 mesh slice (z 4.3, 23 points), nominal CAD geometry.
- Right side: |y| 72.8404 with everything else mirrored. The mirror plane of A. Riser was not read (CAD-09).
- The 20 mm build limb uses the twin's `scaled_25mm` section.
- Line load per mm over the 20 mm width.

## Alternatives considered
Numerical method, not design:

| Approach | Outcome |
|---|---|
| Fixed contact samples (nodes + mid-points) | contact jumps sample to sample; kinks of 1e-5 mm stall fsolve on fine meshes |
| Linearised face offset S′(t/2)w′ | wrong on the R1 blend; non-convex gap; oscillation; contact reported on the steep part of the blend (an early 537 N result is void) |
| Lagged 1/cos face term without its moment | W − ΔU 13 mJ |
| **Point contact at the gap minimum, Newton-linearised face, statics moment (kept)** | W − ΔU ≤ 1.7 mJ, values mesh-independent |

## What I did not do or check
- **The 0.1 mm root mesh does not complete the sweep.**
  - Root response noise there is about 4e-9 rad, against 5e-11 at 0.4.
  - Tried, without fixing it: tighter contact-iteration tolerances, diagonal scaling of the banded solve, damping of oscillating contact points, a larger fsolve difference step (reverted).
  - Values at brace, full draw and rear stop are unaffected.
- **Case TPU 100 MPa × 15 mm does not converge** (no full-draw solution). It is listed as failed. TPU 50 × 15 is the largest cushion reported.
- No friction at the retainer or holder, no contact stress (Hertz on the R1 blend: STR-08), no fatigue knock-down (STR-05), no 3D effects across the width.
- The latched (on-the-nut) position of STR-09 was not rerun with the root.
- Not checked against CAD-09's merged snapshot (still in rework). The values are quoted from `origin/task/CAD-09` `data/cad_snapshots/2026-12-01_asbuilt_2.json` and the SUP lines.
- The upper limbs were not modelled separately (CAD-09: all four have the same s / n).

## For the next lane
- **STR-03:** call `SIM.run_with(design, cad, root=RootOption(tpu_E_MPa=50.0, tpu_width_mm=5.0), tip=TipGrip())` and the rigid `SIM.run`. Take the larger force and strain. Run 100 × 5 and 50 × 15 as the upper bound, and `RootOption(screw_contact=True)` while the head is as drawn.
- **Per-point diagnostics:** `extras["points"][i]` (and `["overtravel"]`, `["brace"]`). Keys: `crown_s` (on the part), `crown_s_section`, `crown_R_N_per_limb`, `rear_*`, `root_rotation_deg`, `strain_holder_pct`, `lift_off_screw_zone_mm`, `gap_to_screw_head_mm`.
- **STR-08:**
  - The limb bears on the R 1.0 front blend from about 110 mm of draw, at 23 N/mm (E 35) to 27 N/mm (E 40, rear stop).
  - The crown spans only 2.6° of the 4.7° root rotation.
  - The limb lifts 0.86–0.91 mm at the M3 head.
  - The rear contact is on the holder's blend at s −40.6 to −42.5.
- **CAD:** the M3 head interference above (Gabriel's screw fix is with the CAD lane). The holder-blend profile was read from the mesh; CAD-09 does not give it.
- **BAL:** request BAL-1796112195.
- **CORE:** request CORE-1796112189.

## Session note
- Winder ran the 51-case study three times with 4 workers, about 15 min each. One pytest at a time; the full suite took about 30 min (the supervisor's note says over 10 min under load).
- No package installed.
- One heredoc failed in the Bash tool (unexpected EOF); the patch was written to a file instead.
