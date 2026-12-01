# Audit STR-10 #2 — PASS

Branch `task/STR-10`, commit `7b21c31`, base `eea6590`, audited 2026-12-01 by AUD-M2 on MSI. Re-audit of `ops/audits/STR-10.1.md` (REWORK, 4 findings).
Scratch: `C:\PX2work\run\AUD-M2.scratch\str10r2\` (this round) and `...\str10\` (round 1). Commands are run from the clone root `C:\PX2work\wt\AUD-M2` with `PYTHONPATH=.` and the task's interpreter, unless stated otherwise.

All four earlier findings are fixed. Every one of the 55 study cases reproduces exactly from the committed code. The default is still byte-identical after the merge of main. The validity flag uses draw_force's own end-of-sweep test and STR-01's existing 0.01 J tolerance; no new threshold is introduced. Table 9 is now the generator's full list, not a subset.

## What it has to do (A.1, my words)

This is unchanged from audit #1 (`str10\A_notes.md`, written before I read the report).
- The 5.0 mm GFRP limb is a lever through its holder.
- The CylLimbRetainer's R 100 crown is the fulcrum on the −n face. Apex s 15.343, n −2.150; crown face s 10.73–19.96; R 1 blends out to s 9.77 / 20.91.
- The RearLimbHolder flat takes the tail on the +n face (s −56.3 to −43.0, n +2.500).
- The TPU, preloaded 0.50 mm, and the M3 head, 0.50 mm off, sit on the +n face over the crown.
- The crown squeeze of 0.35 mm is intended preload.
- Contacts are one-sided and walk with the root rotation. The tip is gripped over the last 20 mm.
- All of this is solved in the whole mechanism at E 30 / 35 / 40, full draw and rear stop, against 517 / 600 N and 1.0 %.

CAD-09 has since merged (state `done` at 12:21:52, 1 min 39 s after this submission at 12:20:13). I re-read `limb_root` from `origin/main:data/cad_snapshots/2026-12-01_asbuilt_2.json` and every value equals `RootGeometry`:
- crown R 100.0, apex 15.3429 / −2.15, blend R 1.0;
- rear flat n 2.5, cushion flat n 2.0, head n 3.0;
- opening 4.15, squeeze 0.85;
- clamp y +72.7404 / −72.8404.

## Assumptions: mine vs the builder's

No change since audit #1; the table there stands. No difference is unexplained.

## Earlier findings: were they fixed?

| # (STR-10.1) | Status | Evidence |
|---|---|---|
| 1. Results / tables not from committed code; TPU 100 × 15 misreported; refine-4 stale | **Fixed** | Rerun at HEAD: all 55 cases match the committed `root_model_results.json` with relative difference 0 on peak, U, fill, strains, W−ΔU, points, draw range, validity, closure, and every full-draw, rear-stop and brace field. TPU 100 × 15: E 40 is reported as a result (632.0 N, 1.056 / 1.066 %, rear stop 737.1 N, −1.73 mJ) and appears in tables 5 and 9 and in the recommendation. E 35 is marked **NO**, with the brace −37.42, the 23.5 mm start, +103.8 mJ and the rear-holder unloading at brace (65.7 → 2.2 N per limb). |
| 2. Screw stop at E 35 only | **Fixed** | Cases `root+tip_screwstop_E30/35/40` and `_tpu50w5_E35/40` are in the study, table 5, table 9, the findings and the recommendation: 637.5 N full draw and 746.8 N rear stop at E 40. These match my round-1 `extra_cases.log`. |
| 3. Convergence text wrong; refine 8 shown as a result | **Fixed** | Table 7 now gives the draw range, smallest step, interval closure and a valid flag. The refine-4 row is 51.49–145.61 mm, 0.062 mm step, −0.54 mJ on its interval, NO. Refine 8 is 3 points at 145.86–145.99, NO. The pointwise sub-table matches my `str10\refine_track.txt` (281 points, 51.489–145.614, max ΔF 2.478e-3 N). The text says plainly that a full twice-halved sweep was not obtained, and the report's acceptance line says so too. |
| 4. `root_geometry.py` missing | **Fixed** | `python docs/strings/root_geometry.py` prints 40 points, "identical within 0.001 mm: True". These agree with my own z-slices (`str10\rear_blend_z.txt`). A test (`test_rear_holder_points_come_from_the_export`) guards it. The `root.py` change is a comment only. |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | None. | | |

## Checked and fine

- **Default unchanged after the merge of main.** `dump_default.py` gives the same SHA-256 at base `eea6590` (from `git archive`) and at HEAD:
  - frozen `bd6950e9…`, cad_baseline `68b890ad…`, probes `6d9695b0…`;
  - 517.012 N, 19.762 J, 1.0004 %.

  Command: `cd str10r2\base_eea && python ..\..\str10\dump_default.py`, then the same from the clone root. Output in `dump_base.txt` / `dump_head.txt`.
- **Reproduction (C).** `python -m px2_twin.sims.string_opt.root_study --out <scratch>\study_rerun.json --workers 4`: 55/55 identical, about 25 min on MSI. Comparison inline in this session; files `str10r2\study_rerun.json` / `.log`.
- **Doc = generator.** `python -m px2_twin.sims.string_opt.root_tables docs/strings/root_model_results.json`: all 319 generator lines are verbatim in root_model.md §3, and no table row there comes from anywhere else (`str10r2\tables_committed.md`).
- **Validity flag is not a new threshold (F).**
  - `starts_at_brace` is the sweep's own break test in `sim.py` (`u_primary[0] > -0.02 or string_x >= brace_x`).
  - `closes` uses 0.01 J, STR-01's stated tolerance (`docs/strings/baseline.md:82`, `ops/audits/STR-01.1.md:58`).
  - No test, check, threshold, tolerance or preset changed in `git diff eea6590 HEAD`. `data/` and `tests/` are untouched by the task.
- **The new test bites.** I removed `or not _valid(c)` from the table-9 filter in a scratch copy. `test_invalid_runs_are_not_listed_against_the_limits` then fails (`str10r2\mut`).
- **Physics and independent root solver.** Unchanged code (root.py comment-only), so the round-1 independent check stands: contact s 19.989, rotation 4.410°, lift 0.862 mm, strain 0.9715 % at E 35.
- **Provenance (H).** Results are labelled simulated. E, TPU and the axial reaction are labelled assumed. The 553 N E-scaled figure is labelled "an estimate, not simulated". Nothing is called validated.
- **Tests.** `python -m pytest -q -p no:cacheprovider` at `7b21c31` on MSI: exit 0, 374 pass marks, 0 F, 0 E (`str10r2\pytest_full.log`, about 25 min).

## Out of scope, does not change the verdict

- **E 35 upper cushion bound.** The recommendation lets STR-03 use 100 × 5 / 50 × 15 at E 35 "or scale from E 40". 50 × 15 gives 538.2 N against about 553 N scaled, which is about 15 N lower. Today the screw stop at E 35 (557.8 N) governs, so nothing changes. Once CAD fixes the screw, STR-03 should take the scaled value or obtain a valid 100 × 15 run at E 35, not 50 × 15.
- **Citation.** CAD-09 merged two minutes after submission. The doc still says "CAD-09 in rework". The next lane touching root_model.md should cite `2026-12-01_asbuilt_2.json` key `limb_root`. The values are identical, so no number moves.
- **Carried from audit #1, still open for STR-08 and CAD:**
  - Contact on the R 1.0 front blend: about 27 N/mm at E 40 rear stop; Hertz p0 about 300 MPa, assumed.
  - The limb lifts 0.55–0.91 mm against a 0.50 mm M3 head gap.
  - The brace pose is set by the cushion pinch when the cushion is stiff.

## Not checked, and why

- **SolidWorks.** Not opened. CAD-09 is merged and audited, and its `limb_root` values equal the twin's.
- **Which E 35 brace equilibrium is physical for TPU 100 × 15.** Not established by the builder or by me. The run is excluded from results and the reason is stated.
- **Refine-4 / refine-8 solver stall.** Not investigated beyond the recorded draw ranges and pointwise agreement. A full twice-halved sweep does not exist. The values agree where computed (≤ 2.5e-3 N, ≤ 4e-5°, ≤ 6e-5 mm) and the stall is declared. I accept that as meeting "results hold" in value, not as a complete sweep.
- **The merged main code outside draw_force** (trigger, ballistics, core changes brought in by `2f7c2fd`). Not audited here; only run through the full suite.
- **Right side mirror plane, upper limbs separately, friction, 3D effects across the width, the latched position.** As in audit #1: not modelled by the builder, and not required by the task.
- **The 236k-line JSON's formatting and line endings.** Not inspected; only its values were compared.
