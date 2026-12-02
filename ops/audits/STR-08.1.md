# Audit STR-08 #1 — REWORK

Branch `task/STR-08`, commit f6c2967b357a719be7de8c52b4d306ad697e9442 (base 091ee591e280), audited 2026-12-02 on WINDER by AUD-W2.
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, run from the clone root with `PYTHONPATH=.`.

One finding sends this back, and it is at the tip. The root work is sound and reproduces exactly. The R 40 retainer pick passes on every point I checked.

## What it has to do (A.1, my words)

The limb is a 5 mm UD-glass strip (20 mm wide in the frozen preset, 25 mm in the CAD). At the root it works as a beam in three-point bending:
- the RearLimbHolder bears on the tension face at the butt end (flat s −56.3…−43, then a blend);
- the CylLimbRetainer crown (R 100, apex s 15.343, R 1 end blends to s 9.77 / 20.91) bears on the compression face;
- the TPU cushion (0.50 mm squeeze, intended preload) sits on the tension face opposite the crown.

Nothing touches the limb at s = 0. The highest moment, and so the peak strain, is over the retainer contact. As the root turns about 4.4° (full draw) to 4.7° (rear stop), the contact walks forward along the crown. The task is to:
- give the contact pressure and the strain on both faces along the root;
- keep the peak-strain section on a smooth crown, not on the R 1 blend, through the rear stop;
- keep the 0.85 mm preload and keep the M3x8 tip (CAD-13, tip at n 4.5) clear of the limb.

At the tip, LimbClamp holds the last 20 mm of the limb in a 5.0 slot between two 2.0 mm 6061 walls. Every component of the cam's force on the limb has to pass through that grip:
- shear and moment, carried as bearing on the walls and their exit edges;
- the **axial force, carried by friction on the two slot faces only.** CAD-09 snapshot `limb_tip_clamp`: the bearing faces are the two slot walls and two R 2.5 width seats. No face bears on the limb's end (a = 0) and nothing passes through the limb.

The task sizes the slot fit and the exit-edge radius. CAD-08 builds both.

## Assumptions: mine vs the builder's

| Item | Primary source (mine) | Builder | Agree? |
|---|---|---|---|
| Root supports, crown R 100 / apex 15.3429 / blends R 1.0 / edges 9.7733, 20.9126 | CAD-09 §1, `asbuilt_2.json limb_root` | same (STR-10 `RootGeometry`) | yes |
| Cushion flat 29.66 mm² with Ø2.5 hole, M3x8 tip n 4.5, s 10.43–13.43 | CAD-13 snapshot and change log | same; cushion as 5 mm wide Winkler, hole ignored | yes (within the 25–100 MPa range) |
| At s = 0 | nothing (CAD-09) | nothing | yes |
| Limb width | preset 20 mm, CAD 25 mm | 15 mm flat (20 mm stadium), worst case | yes |
| Root rotation and contact walk | STR-10: 4.41° / 4.73°, onto the R 1 blend at about 110 mm | same, reproduced | yes |
| Contact modulus | fibres lie in the contact plane (s–n), so the effective modulus is not simply E2 | isotropic E2 12 GPa, bracketed 8–16 | acceptable as a bracket (out of scope 7) |
| Tip loads | from the solved mechanism | M, V, N at the exit from draw_force (simulated) | yes |
| **Tip axial load path** | **friction on the slot faces (no end stop)** | **not considered: "contacts frictionless"; the axial force is printed (−499 / −578 N per cam) but not followed into the grip** | **no → F1** |
| Squeeze 0.85 = 0.35 crown + 0.50 TPU as preload | Gabriel 2026-12-01 | 0.35 geometric in every run, TPU 25 / 50 / 100 MPa | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The tip-clamp pick puts a silicone-adhesive tape in the only axial load path of the limb tip, and opens the slot to a clearance fit, with no grip check.** CAD-08 is asked for three things: §4 T2 (slot = strip + 2 × tape + 0.05…0.10, "sliding fit; the two M4 clamp screws close the clearance"), polyimide tape "on both slot faces" (§2 pick), and T1. Nothing bears on the limb's end face (CAD-09 `limb_tip_clamp.bearing_faces_on_the_limb`: two slot walls and two width seats only). So the axial force reaches the limb by friction on the two faces, through the tape's PSA in shear, held at full draw for as long as the bow stays latched. Nowhere does the study give the M4 clamp force, a friction coefficient, or the grip's capacity against the axial load. The study's own liner definition is "film + silicone adhesive" (`clamp_edge.py LINERS['pi0.08']`). Silicone PSA tapes hold static shear of the order of 0.02 MPa in datasheet holding tests and reach a few tenths of an MPa in short-term lap shear (`assumed`, typical datasheet values). A sustained 0.4–0.55 MPa will make the tape creep: the limb walks in the clamp, the tip moves against the cam axle, and in the worst case the limb pulls out under load. That is a wrong part, and possibly an unsafe one. Even with bare faces, the clearance fit needs a stated clamp force and μ (assumed range) against these loads. | Axial load per limb (`simulated`, E 35 unless stated): **250 N** full draw, **289 N** rear stop; R 40: 248 / 288 N; R 40 at E 40: 283 / **329 N**; R 40 + TPU 50 at E 40: 287 / **332 N**. Shear on 2 × 300 mm² of grip face: **0.42–0.55 MPa**. Normal force needed per face at μ 0.2 (`assumed`): 620–830 N. | `PY -c "import json;R=json.load(open('docs/strings/clamp_edge_results.json',encoding='utf-8'))['results'];[print(k,s,round(abs(R[k]['states'][s]['tip']['N_N'])/2),'N/limb',round(abs(R[k]['states'][s]['tip']['N_N'])/2/600,2),'MPa') for k in ('asis_E35','R40_E35','R40_E40','R40_tpu50w5_E40') for s in ('full','rear_stop')]"` ; `PY -c "import json;d=json.load(open('data/cad_snapshots/2026-12-01_asbuilt_2.json'));print(d['limb_tip_clamp']['which_faces_bear'])"` |

What closes F1:
1. Do not put an adhesive-backed layer on the grip faces. Choose one of these, with a reason:
   - keep the tape off the grip and only on or near the exit edges;
   - no tape at the tip;
   - a free film with no adhesive, keyed by its edges.
2. Size the slot fit with a grip check: the axial load at the rear stop, E 40, cushion stiff (≈ 332 N per limb, simulated), against μ (assumed range, the low end governing) × the clamp force the two M4 screws leave after closing the clearance (preload `assumed`, method stated). Report the margin. If it is thin, the CAD requirement says so. A positive axial stop at the limb's end (a = 0) is an option for CAD-08.
3. Add the tip's axial load path to §1 and §4 of `clamp_edge.md` and to the request to CAD-08.

## Checked and fine

- **Reproduction (C).** I reran `asis_E35` and `R40_E35` with the committed code into my own scratch, redirecting `CACHE` (scratch `rerun.py`, `cmp.py`). Every quantity printed matches the committed JSON exactly:
  - as drawn: 510.536 N, 19.9755 J, 0.9715 %, rear stop 599.58 N / 1.0387 %, full-draw p 317.29 MPa on the blend at s 19.898–20.047;
  - R 40: 506.258 N, 19.7383 J, 0.9645 %, 48.66 MPa on the crown at s 17.897–18.711, rear stop 49.02 MPa at 18.136–18.963;
  - front tangent 6.729° against 4.598°;
  - M3x8 gaps 1.631 / 1.187 / 1.145 (as drawn) and 1.632 / 1.286 / 1.252 (R 40);
  - W − ΔU −1.34 / −1.33 mJ.
- **Case the builder did not run (R 40 + TPU 100 MPa, E 35, simulated).** 519.6 N, 0.9919 %. The contact stays on the crown at full draw (s 17.20–18.49, 77.4 MPa) and at the rear stop (17.39–18.71, 77.8 MPa). The screw gap is at least 1.333 mm. The pick holds at the top of the cushion range. The rear stop is 610.3 N, above 600 N, which is STR-09's known finding and not caused by this task.
- **Independent Hertz check.**
  - R 40: q 31.0 N/mm, limb curvature 1/259 (0.964 % / 2.5 mm) on the concave compression face, so R* = 47.3 mm. With E* 11.27 GPa, p0 = 48.5 MPa, against 48.7 from the solver.
  - As drawn: R 1 gives 331 MPa. The solver's 317 MPa is a contact that straddles the crown-to-blend tangent, so 317 is plausible.
  - E 40: p scales as √(40/35), giving 52.0 MPa (table 9).
- **Solver.** `contact_line.influence` is the plane-strain uniform-strip kernel (Johnson eq. 2.25), with the constant absorbed into δ. The Hertz tests pass at R 1, 47 and 163.
- **Convergence (D).** Halving the contact strips twice (120 / 240 / 480) moves p by ≤ 0.03 MPa in my reruns, in both directions. The builder's beam refine 2 and junction 22 → 24 give identical values. Beam refine 4 stalls (STR-10, already audited). I did not rerun it.
- **Rule as written (B).** All 13 acceptance lines are addressed:
  - The two-part criterion is tested on the contact position from the solver, not on a nominal angle. R 40 keeps 1.07 mm of crown before the blend at the rear stop.
  - The R 2 blend case (5.39°, 0.79° margin) checks: tangent point 15.3429 + 3.752, asin(3.752 / 40) = 5.38°.
  - The task text's "addresses the wrong face" is not repeated.
  - The superseded R 250 alternative is correctly dropped, per SUP 02:05.
- **Gaming (F).** The diff adds one opt-in flag (`record_profile`, default False) and a profile dump to `draw_force`. `test_default_is_unchanged` passes. No test, threshold, check, preset or snapshot changed. R 40 is not tuned to a limit: its margin is 2.1°. The searched range contains R 40 / R 60 with the apex offset / R 100. The pick sits at the small-radius end because that end buys the rotation margin; that trade is explained.
- **Tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/sims/string_opt/test_clamp_edge.py px2_twin/sims/draw_force/test_root.py tests/test_drift.py tests/test_line_endings.py`: all passed, 146 tests, as in the builder's report.
- **Provenance (H).** Labels are present and true. The tip numbers are `assumed`. "Validated" appears only in "nothing is … validated".
- **Retainer machinability.** The crown is a 2.5D profile in the s–n plane, extruded along the post axis. Side-milled with the post vertical, it needs nothing below Ø2. Sagitta: R 40 is 0.415 mm at ±5.75, R 100 is 0.165 mm.
- **Root pick (E).** No knife edge in the s–n plane: the limb bears on R 40 through the rear stop. The strain fraction at the last contact is 1.000, honestly reported as unavoidable for a fulcrum. The M3x8 stays at least 1.145 mm clear in every variant.

## Not checked, and why

- **SolidWorks / real Sketch4 with R 40.** I am on WINDER with no CAD lane. The model treats the crown's side faces as vertical, which reproduces the R 100 tangent point at s 19.959. The real 20° side lines with R 40 could put the tangent point slightly elsewhere. CAD-08 must confirm the front tangent is at least 6.7° after the edit.
- **The other 13 cases** were not rerun: E 40, refine 2, junction 24, TPU 25 / 50 / 100, tangent, blend R 3, R 60. Two committed cases reproduced bit for bit with the same code path, plus one new case.
- **Twice-halved beam mesh and draw step.** Not rerun: STR-10's audited result, plus the builder's refine 2.
- **Orthotropic contact modulus.** Not computed independently. The fibres in the contact plane probably raise E* above the E2 value; the 8–16 GPa bracket likely covers it.
- **The true tip edge pressure** (between 7 and 210 MPa): no model exists, and I built none.
- **Dynamic loads** (shot, dry fire) at the root and the tip: BAL's scope.
- **Right-hand mirror parts:** not read by CAD-09.
- **Renders.** The builder produced no images, and I rendered none. The geometry checks were numeric.
- **Full pytest suite:** not run, by protocol.

## Out of scope (do not change the verdict; worth fixing in the same pass)

1. **§4 R4** says "the R 40 arc ends 0.41 mm lower than the R 100 arc at ±5.75". It is 0.415 below the apex and **0.25** below the R 100 arc (0.415 − 0.165). CAD-08 uses that row as a check.
2. **§4 R2** names `D1@Sketch2 4.85 (post radius)` as the feature that sets the apex height. Changing it to 4.77 also shrinks the Ø9.7 post. State the target as "apex n −2.230" and let CAD-08 choose the feature.
3. **§5** says an R 0.5 break at the crown's sharp far end (w +9.9) "is part of R1", but row R1 does not list it. It matters only for the CAD's 25 mm limb, where the peak-strain section would bear on that edge 0.1 mm inside the flat. Add it as a row or drop the sentence.
4. **Machining:** the R 2.6 crown-to-flange fillet is an inside floor fillet. The side of a flat Ø6 end mill cannot make it; it needs a corner-radius or ball cutter. This feature exists already and is unchanged.
5. **Root tape:** silicone PSA under a sliding line contact at about 42 MPa (friction shear of a few MPa locally) is likely to walk or creep. Add it to the coupon test. It is replaceable, as stated.
6. Acceptance line 1 asks for both-face strain at brace as well. It is in the JSON but not in a table (table 6 is full draw only).
7. **Tip exit radius:** R 1.0 is picked on a 210 / 224 MPa upper bound. Next to the 2.0 mm wall with its 0.5 outer chamfer, R 1.5 probably fits (strong over minimal). Worth a line.
8. The cushion's Ø2.5 pilot and the 5 mm of M3 thread in the TPU make the cushion locally stiffer and the flat 14 % smaller. The 25–100 MPa bracket likely covers both. Say so.
