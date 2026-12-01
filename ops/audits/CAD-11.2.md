# Audit CAD-11 #2 — PASS

Branch `task/CAD-11`, commit `b71c75284253643274ac2df646a7f57d22cbe695` (base `fbade44d02ef`), 2026-12-01, auditor AUD-M on MSI.
Scripts and logs in `C:\PX2work\run\AUD-M.scratch\CAD-11\`. `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Scratch copy of the head: `...\CAD-11\repo2`.

All three findings of audit CAD-11.1 are fixed. The new values agree with my independent figures from round 1, to 0.001 mm. The outputs regenerate byte-identically. Nothing in the fix breaks anything I checked.

## What it has to do (A.1, my words)

Unchanged from audit #1. This is a read-only measurement task on the LeftCam grooves (cable after R28, primary track and its ends, pitch curve keys), the carriage hooks (edge, break, seat profile, what lies between and beside the plates, one section with the cord), the kink rule for hooks and nut, the nock, and the right tip clamps. Values come from part features, not meshes. Both sides are read, requests go to STR and TRIG with keys, and pytest must be green.

## Assumptions: mine vs the builder's

These are as tabled in audit #1 (`ops/audits/CAD-11.1.md`). The three rows that disagreed now agree:

| Item | Mine (primary source) | Builder now | Agree? |
|---|---|---|---|
| Cable R5 seated end | Fillet4 end round, cord seated to 148.80°, 8.052 mm, fixed point to last seated 69.072 (STEP face #94407 and builder raw) | `R5_corner.a_to_deg` 148.798, `len_mm` 8.0521, `length_fixed_point_to_last_seated_cord_mm` 69.073; sweep values kept under `sweep_*` with their meaning stated | yes |
| SliderSpacer | gap 5.605 (notch bottom), 5.327 (no-sliding seat), lower edge 2.728, z_C 21.397…26.912, nearest point R3 corner C(3.198, 22.696) | the same numbers | yes |
| Seat | two seats by friction (CAD-09) | snapshot, doc and both new requests: two seats, μ 0.1795 | yes |

## Findings

None.

## Earlier findings, re-checked

| # (audit 1) | Status | Evidence |
|---|---|---|
| F1 cable groove end | **Fixed** | `end_rounds()` finds all three Fillet4 z-axis rounds from the raw faces and puts each on its pitch arc. Each round's angle lies inside its own segment span: cable R5 148.798 (sweep end 166.119); cable anchor R7.5 126.339 in the clockwise span −104.6 → 114.85; primary anchor R7.5 74.202 in −42.15 → 85.69. The R5 depth profile (1.406 at 155.7°, 1.176 at 160.9°, 0.838 at 164.4°, 0.333 at the cap) matches my 1.43 / 1.23 / 0.89 / 0.35 at 155 / 160 / 164 / 166.1°. `path_from_open_end[0]` still starts at the sweep end, and `path_note` says so. |
| F2 SliderSpacer | **Fixed** | R3 corners are taken as arcs over their tangent-point spans, the cord radius is subtracted once, and the z range is taken over the full outline. New check `F2_spacer_R3_arcs_have_two_tangent_points` passes. The doc text and the side-load backing text now say 2.73. |
| F3 stale requests | **Fixed** | STR-1796142691 supersedes items (2), (4) and (5) of STR-1796117535: the R5 seated end and keys, two seats, the spacer 2.728 / 5.605 / 5.327, and STR-12's 2.89 → 2.728. TRIG-1796142703 supersedes the seat sentence of TRIG-1796117545 (two seats, μ 0.1795) and carries O1 (line of action C(−1.156, 18.669)). The keys they cite (`hooks.seat_points`, `hooks.seat_choice`, `hooks.bearing_edge.line_of_action_note`, `cam.cable_track.end_rounds` and the others) exist in the snapshot. |
| O1 line of action | Answered | `hooks.bearing_edge.line_of_action_note`, and stated in the TRIG request. |

Reproduce:
- `git -C C:\PX2work\wt\AUD-M archive b71c752 data/cad_exports/2026-12-01_CAD-11_raw data/cad_exports/tools/build_cad11.py data/cad_exports/2026-11-30_v1/transforms.json data/cad_snapshots docs/cad | tar -x -C ...\CAD-11\repo2`
- then `PY data/cad_exports/tools/build_cad11.py` (32/32 checks)
- then `cmp` each output against `git show b71c752:<path>`. All three are identical.

## Checked and fine

- **C. Reproduction.** The builder rerun in scratch gives 32/32 checks. The snapshot, `cam_grooves_hooks_cam.png` and `cam_grooves_hooks_hook.png` are byte-identical to the branch.
- **No new CAD reads.** `git diff --stat b80ecbb HEAD` shows no change under `data/cad_exports/2026-12-01_CAD-11_raw`. The rework is computed from the round-1 reads, which audit #1 checked against the 2026-11-15 STEP. SolidWorks was not needed, and the read-only proof of round 1 stands.
- **Everything from audit #1 "Checked and fine" still holds.** That covers: the primary track (R6 to 132.08°, 23.046 straight, R8 hub, 108.264 guided), the flat and R33 grooved at 179.94°, the sharp hook edge at |y| 10.0, the kink rule (hooks y ±10.0 R1.5; nut y ±2.9 R2.0), no nock in the CAD, and the right tip clamps (0.0907 / 0.0422). The values in the snapshot are unchanged.
- **Doc and report consistency.** I searched `docs/cad/cam_grooves_hooks.md` and `ops/reports/CAD-11.md` for 166.1, 2.89, 5.85, 5.487, 9.56, 70.58 and "one seat". Every hit is either the corrected value or the old value stated as superseded.
- **Figures.** The cam view marks the cable seated end 148.80° and the sweep end (depth 0.33). The hook section draws the Ø3 cord at all four seat points.
- **F. Gaming.** `git diff --name-only fbade44d02ef HEAD` lists none of `tests/`, `px2_twin/`, `ops/run/` or `ops/state/`. No threshold or check is changed; the checks were only added (F1 ×2, F2 ×1). Author and committer are the px2-msi noreply address. No personal data.
- **H. Provenance.** Seat choice is `assumed`; the rest is CAD geometry or derived from it. Nothing is `measured` or "validated".
- **Dependency.** CORE-27 is merged into HEAD (0ff4a53). The snapshot and raw-folder names are unchanged, so its drift classification applies.
- **pytest.** `PY -m pytest -q -p no:cacheprovider` on b71c752 exits 0: 483 progress dots, no F and no E, in 19 min 02 s. This agrees with the builder's 483. The only warning is the IntegrationWarning in `test_sections_ripped.py`, which comes from main. Log: `C:PX2work
unAUD-M.scratchCAD-11pytest_b71c752.log`.

## Observations (do not change the verdict)

- **O1. Stale test line in the report.** Acceptance row 5 of `ops/reports/CAD-11.md` (line 78) still says "422 passed … (commit 6091329)". The `## pytest` section (line 118) gives 483 on the rework merge. Code at HEAD is identical to that merge (`git diff --name-only 88f7716 HEAD` lists only the doc and the report), and my own run above covers HEAD. The lane can fix the row text at merge.
- **O2. Hook section: spacer drawn incomplete.** The SliderSpacer is drawn as R3-arc dots and four end points only (`ms=1`). Its straight sides are not drawn, so on the figure it reads as two loose arcs. The numbers are correct. Drawing the full outline would make the section clearer for TRIG-13.
- **O3. Primary anchor-end round not on the cam figure.** It is in the keys (74.20°). It lies beyond the fixed point, so it is not needed.

## Out of scope (for the supervisor)

As in audit #1, and still open:
- **Hook plates.** 1.9 mm 6061-T6 with a sharp 90° edge under the cord at 600 N-class loads (STR-12, CAD-05).
- **Cam groove z.** The 0.12 mm A. Cam z offset (SUP-1796101152).

## Not checked, and why

- **SolidWorks.** Not opened. The rework adds no CAD read, and the raw folder is unchanged since audit #1. The round-1 limits still apply: Fillet4's edge list and the Sketch2/Sketch9 dimensions were not seen directly; NutV2 and MirrorLeftCam were checked only against the builder's raw read; the right clamps share the CAD-01 transforms.
- **Whether STR and TRIG have acted on the correction requests.** They are filed and open. Acting on them is the consumers' work, not this task's. STR-12's `docs/strings/baseline.md` still says 2.89 until STR picks the request up.
- **Full-draw B values and which latch_contact source is current.** Not re-derived, as in round 1.
