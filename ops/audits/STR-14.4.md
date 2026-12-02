# Audit STR-14 #4 — REWORK

Branch `task/STR-14`, commit `e64241d595747959bef37b63428e8519cb2fd5e2` (base `f8ba87715534`). The rework-3 changes were reviewed with `git diff f77a0d47 HEAD`, where f77a0d47 is the builder's merge of main. Auditor AUD-W2 on WINDER, 2026-12-01. This is a re-audit after STR-14.1, STR-14.2 and STR-14.3, following SUP's one unpark at 20:20.

Provenance of every number below:
- Positions, tensions and clearances are `simulated`: draw_force 1.3.0 via `cam_variants.solve` on this branch. Positions do not depend on E.
- Geometry comes from the export mesh `data/cad_exports/2026-11-30_v1` and from CAD-02's string read (`data/cad_snapshots/2026-12-01_asbuilt.json`).
- The hand-formula stresses are `assumed`.
- Nothing is measured.

Conventions:
- `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the repository root.
- Scripts are in `C:\PX2work\run\AUD-W2.scratch\r4\s\` (README there).
- Coordinates are in the cam frame (LeftCam part x-y, origin on the axle).

## What it has to do (A.1, my words)

The task is the same as in STR-14.3, narrowed by SUP 20:20. The primary string's end eye needs a post that:
- exists on the re-cut part;
- is held by material that carries the primary tension;
- is never touched by either free cord through the whole rotation.

The rotation runs over brace, the draw and the over-travel, and it must hold **for the strings as Gabriel will actually build and use them**. A post that clears the cords only at the nominal string lengths will not be clear on the bow.

The primary's path to the moved post must be re-solved, and its built length given for STR-03. H2 is today's primary eye post (CAD-02).

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Match |
|---|---|---|---|
| Primary eye on H2 (Cut-Revolve1) | CAD-02 `strings.Load.primary.sketch.Sketch2` (audit STR-14.3) | same. Test `test_cad02_primary_end_eye_is_on_h2_and_leaves_r10` | yes |
| Today's eye | throat 12.0 from the post, legs 10.119, R6.45 pitch | same, unchanged | yes |
| Tail leaves the dead end's R10 groove | CAD-11 R10 −90° → 27.492° about (0.4394, −22.5068). CAD-02: today it leaves at −19.8° | leaves at −5.15° (D), tail 22.12 | yes (inside the groove) |
| Layers in z | mesh: primary z_part 0.3..4.0 (cord 0.6..3.6), cable −4.0..+0.3 | same. Lobe clearance checked on the z 3.8 section | yes: I checked z 0.35 to 3.95 (below) |
| Free-span states | the solved brace, draw and over-travel states | same | yes, **at the nominal string lengths only** (F1) |
| String lengths as built | Hand-made Dyneema strings with served eyes, tuned by twisting, which creep. The doc itself counts on 32 mm of primary creep (§1, "Why D") | exact nominal `dLp`, `dLs` | **no** (F1) |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The moved post clears the cords only at the exact nominal string lengths.** `primary_post` places the post where the smallest margin is largest (D 0.37, E 0.14 mm). It does this on one solve at the sized `dLp`/`dLs`. Each clearance moves by about 0.4–0.9 mm per mm of string length. A string 1 mm off, or about 1 mm of primary creep, breaks the 1.0 mm minimum. About 1.5–3 mm puts the free cord **on** the post or the eye. That is the "Tolerance realism" item of standard E, applied to strings. The doc's own §1 claims D's primary can creep 32 mm before going slack. With the post, the primary rubs its own end eye mid-draw after about 3 mm of creep (+2 mm already leaves 0.50 mm). The task needs the post to be clear "through the whole rotation" (SUP 20:20) on the bow as built, not on one ideal length. | D at 30 mm. The post is fixed at (13.4618, 10.5778); only the strings change. Each cell is pillar/lug to free cable / eye to free primary, cord surface, mm (min 1.0):<br>• nominal: **1.388 / 1.373**<br>• cable +1: 0.905 / 2.296; cable +2: **0.421** / 3.207<br>• cable −1: 1.730 / **0.440**; cable −2: 1.954 / **−0.503 (contact)**<br>• primary +2 (creep): 1.863 / **0.497**; primary −2: **0.616** / 2.237<br>• both +2: 1.196 / 2.348; both −2: 1.587 / **0.377**<br>So 1.0 mm holds only for the cable within about −0.4…+0.8 mm and the primary within about −1.0…+0.85 mm.<br>E: cable +1 gives 0.679 and cable +2 gives **0.209**, both pillar to cable. Primary −2 gives **0.396**. E's eye side is robust (≥ 3.0). The nominal values reproduce the builder's 1.389 / 1.373 (D) and 1.151 / 4.71 (E). | `PY C:\PX2work\run\AUD-W2.scratch\r4\s\lensens.py D` (and `E`). It re-solves with `cv.solve(spec, …, dLp + δp, dLs + δs, hand=False)` and measures the solved `cable_states`/`primary_states` against the committed post with `cam_report._rays_pts_dist`. About 2 min each on 3 processes. |
| 2 | **The placement test does not catch a broken primary-lobe check.** `test_primary_post_leaves_h2_and_places_a_post_that_passes_every_check` still passes with `_primary_lobe_points` mutated to a single point 1 000 mm away. That means the eye, legs and tail are checked against no part at all. The free-span mutation the report quotes (`_rays_pts_dist` → 99) is caught. | 1 of 2 mutations survives | `PY C:\PX2work\run\AUD-W2.scratch\r4\s\mut.py` → `lobe far away … PASSED (mutation survives)` |

What the rework needs:
1. Place the post, for D and E, so that every clearance in POST_MINS holds over a **stated string-length band**, labelled `assumed`. The band should cover cable and primary at least ±2 mm independently, plus the primary creep the doc relies on, or a creep limit stated as a maintenance rule. Re-solve at the corners of that band; positions do not depend on E, so that is a few minutes per corner. Report the margins at the worst corner.
2. If no placement holds the band:
   - say so, with the largest band that can be held;
   - say what would buy more room (for example a smaller eye, a different tail angle, or a post that is not today's R6.45 boss);
   - and give the string tolerance or creep limit Gabriel would have to keep. A tolerance he has to keep on his strings for the cords to clear the cam is his decision, so that case comes back as a request to SUP, not as a pass.
3. Make the placement test fail when the lobe check is removed, for example by asserting the lobe clearances against known values or with a lobe point placed in the way.

## Earlier findings

STR-14.3:

| # | Status | Evidence |
|---|---|---|
| F1: D and E have no primary termination (H2 assumed removed) | **Fixed in substance, at nominal lengths.** F1 of this audit is the remaining defect. | The post moves to a supported point (D (13.4618, 10.5778), E (12.9393, 11.1682)). It is today's boss, groove, hole and eye, on a cable-layer pillar and a lug of the disc. The lower edge is 12.3° (D) past the cable groove's end. The tail is tangent to R10 at −5.15° and today's eye geometry is kept; test `test_post_layout_…` checks this and I recomputed it. The H2 wording is corrected in doc §3, in `geometry.*.cable.keeps.H2` and in `primary.note`. The built length is given: D fixed point → throat 36.93 (+17.50), nut → throat 267.48. The SUP alternative (the axle-hub dead end) is not used. |
| O1 new cable | stated in §5 | |
| O2 E 608 N at the rear stop at E 40 | on every E row (§1, §5) | `widened.E.at_E["40.0"].over_600_at_rear_stop` = true |
| O3 grep the snapshots before a request | done: the test reads CAD-02 | |
| O4 primary lobe round H1 | still not checked; listed | |

STR-14.1 and STR-14.2 findings stay fixed. The regenerated rows are identical, so nothing in the solve moved.

## Out-of-scope observations (do not change the verdict)

- **O1. The lug hand formula leaves out the largest term.** The eye pulls at the cord centre, z_part 2.1. The lug's mid-plane is at z_part −1.85, so the pull is 3.95 mm out of the lug's plane. On the neck the doc uses (12.78 × 4.3), that adds out-of-plane bending of 6 × 301.9 × 3.95 / (12.78 × 4.3²) = **30.3 MPa**. The doc gives 17.4 MPa in-plane only. Combined, that is about 48 MPa: roughly 17 % of the assumed 276 MPa, not "under 7 %" (doc §3, load table). The conclusion holds, but the figure printed for Gabriel is wrong. Fix it on the next pass.
- **O2. Thin wall.** The Ø6.97 hole to the boss's groove bottom R4.95 leaves a 1.465 mm wall, under the 2.0 mm trigger. It is today's Cut-Revolve1, copied, and the builder flags it. At 1.5 × 302 N the boss stays under 25 MPa (`assumed`). The builder notes that CAD-02 shows nothing through the hole, so a solid core is free strength for the CAD attempt. I agree; it should be in the CAD list, not only in the report.
- **O3. Shot over-run past brace.** For D, the eye to the free primary is 5.91 mm at brace and *falls* into the draw, with its minimum of 1.373 mm at state 93, mid-draw. Past brace the free primary moves away from the eye. The pillar to the free cable is 20.2 mm at brace. So a cam rotating past brace on the shot does not approach the post (`perstate.py D`).

## Checked and fine

- **Reproduction (C).** I ran `PY -m px2_twin.sims.string_opt.cam_variants report --procs 4` on a `git archive HEAD` copy in `r4\src` and compared it with the committed metrics: **30,122 values, 15 differences, all of them `rows[].runtime_s`** (`r4\s\cmp.py`).
- **Primary-layer clearances along z.**
  - The builder checks on the z 3.8 section. I sectioned at z_part 0.35, 0.7, 1.5, 2.1, 3.0, 3.5 and 3.95.
  - Eye: ≥ 1.465 (D) / 1.414 (E). Legs: ≥ 1.133 / 1.009. These are the minimums at z 0.35, in the bottom flange.
  - Tail, outside the R10 groove: ≥ 3.235 / 2.873.
  - The builder removes mesh segments within r + 1.0 of H2. Those are only H2's own boss and hole: radii 3.695–6.448 about H2. No lobe material is removed (`lobe.py`, `tail.py`).
- **Per-state reproduction.** D's minimums are 1.373 (eye to free primary, state 93) and 1.388 (pillar to cable, the last over-travel state, the rear stop). They match the metrics (`perstate.py`).
- **Lug construction.** The lower edge is tangent to the disc 43.5° past the last leaving angle, which keeps 3.0 mm to the free-cable line by construction. The fillet is R1.5 (≥ R1.05). The upper edge is a convex common tangent, with no inside corner. The pillar's inner edge, 10.67 from the axle, merges into the R11 disc. The Ø6.97 hole is 13.6 from the axle, clear of the disc. The whole post is inside today's R33.56.
- **The post load direction is fixed in the cam frame**, because the tail is a dead end. The full primary tension is taken, with no wrap friction counted, which is conservative.
- **Gaming (F).**
  - The task's own diff (`git diff f77a0d47 HEAD --stat`) touches only `string_opt/*.py`, `docs/strings/*` and the report and archives.
  - The test diff adds lines only. `cam_variants.py` adds lines only.
  - `anchor_ok` now also needs the post to pass, so it only adds rejections.
  - No preset, snapshot or threshold was touched.
- **Provenance (H).** The labels are correct. Hand formulas are `assumed`, and nothing is called validated.
- **Full suite**: see below.

- **Full suite** on WINDER at e64241d (`PY -m pytest -q -p no:warnings -p no:cacheprovider`):
  - exit code 0, **538 passed**, with no F, E, s or x; this matches the builder's 538;
  - the clone was still clean afterwards;
  - log: `C:\PX2work\run\AUD-W2.scratch\r4\fullsuite.log`.

  It was slow: 52 tests in the first ~15 min, while two other pytest runs and my generator rerun were going. I logged it with `event info`. Acceptance line 4 holds.

## Not checked, and why

- **SolidWorks.** Not a CAD task. H2's role comes from CAD-02's sketch read.
- **Where a robust post could go.** That is the builder's job; I only measured the committed one.
- **Cord elastic stretch and twist tuning as separate effects.** I varied the built length as a single ±1/±2 mm. The real band, and how much creep to plan for, is the builder's to state.
- **FE of the post, lug and disc.** I only did the hand check in O1.
- **The cable from the cam to the post, the Tensioner, and the primary lobe round H1** (STR-14.3 O4).
- **Convergence of the post placement at k = 2, 4.** The leaving states move ≤ 2e-5 mm with k (STR-14.3), which is negligible against F1's sensitivities.
- **The −y cam** (a mirror, per CAD-11) and the Preload strings.
